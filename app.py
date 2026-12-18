import streamlit as st
import os
import json
import logging
import csv
import datetime
from config.settings import DB_PATH, DATA_DIR
from src.database import (
    init_db, get_job_roles, save_analysis, get_analysis_history, 
    clear_history, delete_analysis, add_job_role
)
import resume_parser
import text_cleaner
import skill_extractor
import job_matcher
from resume_parser import extract_contact_info
from src.visualizer import (
    plot_role_comparison, plot_skill_gap, plot_top_skills, plot_upload_activity, 
    plot_match_scores, plot_gauge_chart
)
from roadmap_generator import generate_weekly_roadmap
from src.report_generator import generate_html_report

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize DB on load
init_db()

# Page configuration
st.set_page_config(
    page_title="TalentLens AI | Resume Analyzer & Matcher",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Sleek CSS Injection for Premium Visual Presentation
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

/* Glassmorphism card utility */
.glass-card {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 1.5rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
}

.main-header {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 50%, #EC4899 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.8rem;
    font-weight: 800;
    text-align: center;
    margin-bottom: 0.5rem;
}

.subheader {
    font-size: 1.2rem;
    text-align: center;
    color: #A1A1AA;
    margin-bottom: 2.5rem;
}

.tag-badge {
    display: inline-block;
    padding: 0.4em 0.8em;
    font-size: 0.85rem;
    font-weight: 600;
    border-radius: 20px;
    margin-right: 0.5rem;
    margin-bottom: 0.5rem;
    text-transform: capitalize;
}

.tag-matched {
    background-color: rgba(16, 185, 129, 0.15);
    color: #10B981;
    border: 1px solid rgba(16, 185, 129, 0.3);
}

.tag-missing {
    background-color: rgba(239, 68, 68, 0.15);
    color: #EF553B;
    border: 1px solid rgba(239, 68, 68, 0.3);
}

.tag-neutral {
    background-color: rgba(99, 102, 241, 0.15);
    color: #6366F1;
    border: 1px solid rgba(99, 102, 241, 0.3);
}

.metric-box {
    background: rgba(124, 58, 237, 0.1);
    border: 1px solid rgba(124, 58, 237, 0.2);
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
}

.metric-num {
    font-size: 2rem;
    font-weight: 700;
    color: #8B5CF6;
}

.metric-label {
    font-size: 0.9rem;
    color: #D1D5DB;
}

.sidebar-title {
    font-size: 1.5rem;
    font-weight: 700;
    margin-bottom: 1rem;
    background: linear-gradient(135deg, #8B5CF6 0%, #EC4899 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR NAVIGATION -----------------
with st.sidebar:
    st.markdown('<div class="sidebar-title">🔮 TalentLens AI</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    navigation = st.radio(
        "Navigate",
        ["📁 Resume Analyzer", "💼 Job Roles & Roadmaps", "📊 Database Dashboard", "⚙️ Admin Settings"],
        index=0
    )
    
    st.markdown("---")
    st.markdown("### About TalentLens")
    st.write(
        "An NLP-driven screening & recommendation system built with spaCy, TF-IDF Cosine Similarity, and SQLite."
    )
    st.caption("Version 1.0.0 | Developer Mode")

# ----------------- RESUME ANALYZER -----------------
if navigation == "📁 Resume Analyzer":
    st.markdown('<h1 class="main-header">🎯 AI Resume Analyzer & Recommendation</h1>', unsafe_allow_html=True)
    st.markdown('<div class="subheader">Upload your resume to extract skills, evaluate compatibility scores, and chart learning paths.</div>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Upload Resume (PDF or DOCX format)",
        type=["pdf", "docx"],
        help="Upload standard PDF or DOCX file. The system will extract details automatically."
    )
    
    if uploaded_file is not None:
        file_bytes = uploaded_file.read()
        filename = uploaded_file.name
        
        # Validate File Size (5MB limit)
        max_size_mb = 5.0
        file_size_mb = len(file_bytes) / (1024 * 1024)
        
        if file_size_mb > max_size_mb:
            st.error(f"❌ File size exceeds the limit of {max_size_mb}MB. Uploaded file is {file_size_mb:.2f}MB.")
        else:
            st.info(f"📄 **Uploaded File:** {filename} ({file_size_mb:.2f} MB)")
            
            with st.spinner("Extracting resume contents and matching job roles..."):
                try:
                    # 1. Parse Raw Text
                    raw_text = resume_parser.extract_text(file_bytes, filename)
                    
                    # 2. Clean Extracted Text
                    cleaned_text = text_cleaner.clean_text(raw_text)
                    
                    # 3. Extract profile details
                    contact_info = extract_contact_info(raw_text)
                    
                    # Extract skills using custom dictionary
                    dict_path = os.path.join(DATA_DIR, "skill_dictionary.csv")
                    skills_payload = skill_extractor.extract_skills_from_text(cleaned_text, dict_path)
                    extracted_skills = skills_payload["skills_by_category"]
                    total_skills_found = skills_payload["total_skills_found"]
                    missing_categories = skills_payload["missing_categories"]
                    
                    # 4. Compute Job Overlaps & Recommendations
                    jobs_csv_path = os.path.join(DATA_DIR, "job_roles.csv")
                    flat_candidate_skills = skills_payload["flat_skills"]
                    matches = job_matcher.match_candidate_to_jobs(flat_candidate_skills, jobs_csv_path)
                    
                    # Save to database
                    analysis_id = save_analysis(filename, contact_info, extracted_skills, matches)
                    
                    st.success("Analysis successfully completed and saved!")
                    
                    # Layout divisions
                    col_left, col_right = st.columns([1, 1])
                    
                    with col_left:
                        st.markdown("### 👤 Candidate Information")
                        st.write(f"**Name:** {contact_info.get('name', 'Unknown Candidate')}")
                        st.write(f"**Email:** {contact_info.get('email', 'Not Found')}")
                        st.write(f"**Phone:** {contact_info.get('phone', 'Not Found')}")
                        
                        # Social profile links
                        links_str = []
                        if contact_info.get("github"):
                            links_str.append(f"[GitHub]({contact_info['github']})")
                        if contact_info.get("linkedin"):
                            links_str.append(f"[LinkedIn]({contact_info['linkedin']})")
                        
                        if links_str:
                            st.write(f"**Profiles:** {' | '.join(links_str)}")
                        else:
                            st.write("**Profiles:** No social profiles identified.")
                            
                    with col_right:
                        if matches:
                            top_job = matches[0]
                            fig_gauge = plot_gauge_chart(top_job['match_score'], top_job['job_title'])
                            st.plotly_chart(fig_gauge, use_container_width=True)
                        else:
                            st.warning("⚠️ No job recommendations could be calculated. Please ensure the uploaded resume is readable and contains technical skills.")
                    
                    st.markdown("---")
                    
                    # Tabbed analysis results
                    tab_skills, tab_match, tab_roadmap, tab_report, tab_raw = st.tabs([
                        "🛠️ Extracted Skills", "📊 Compatibility Overview", "🗺️ 4-Week Roadmap", "📄 Evaluation Report", "📝 Extracted Raw Text"
                    ])
                    
                    # Tab 1: Extracted Skills
                    with tab_skills:
                        st.markdown("### Extracted Skills Summary")
                        col_sk1, col_sk2 = st.columns([1, 2])
                        with col_sk1:
                            st.metric("Total Skills Found", total_skills_found)
                        with col_sk2:
                            if missing_categories:
                                st.warning(f"⚠️ **Missing Skill Categories:** {', '.join(missing_categories)}")
                            else:
                                st.success("🎉 **Fantastic!** Your resume contains skills from all predefined categories!")
                                
                        st.markdown("---")
                        st.markdown("### Extracted Skills by Category")
                        has_skills = False
                        for category, skills in extracted_skills.items():
                            if skills:
                                has_skills = True
                                st.write(f"**{category} ({len(skills)}):**")
                                badges_html = "".join([f'<span class="tag-badge tag-neutral">{s}</span>' for s in skills])
                                st.markdown(badges_html, unsafe_allow_html=True)
                                
                        if not has_skills:
                            st.info("No technical or soft skills matched our vocabulary in the uploaded resume.")
                    
                    # Tab 2: Compatibility Overview
                    with tab_match:
                        st.markdown("### Match Rankings and Details")
                        if matches:
                            col_radar, col_bar = st.columns(2)
                            with col_radar:
                                fig_radar = plot_role_comparison(matches)
                                st.plotly_chart(fig_radar, use_container_width=True)
                            with col_bar:
                                fig_bar = plot_match_scores(matches)
                                st.plotly_chart(fig_bar, use_container_width=True)
                            
                            # Structured details list showing top 3 recommended jobs
                            st.markdown("### 🏆 Top 3 Recommended Jobs")
                            for idx, match in enumerate(matches[:3]):
                                with st.expander(f"⭐ Rank {idx+1}: {match['job_title']} ({match['match_score']}% Match)"):
                                    st.write(f"**Description:** {match['description']}")
                                    st.info(f"💡 **Why Recommended:** {match['why_recommended']}")
                                    
                                    col_mat, col_mis = st.columns(2)
                                    with col_mat:
                                        st.write("**Matching Required Skills:**")
                                        if match["matched_skills"]:
                                            m_html = "".join([f'<span class="tag-badge tag-matched">{s}</span>' for s in match["matched_skills"]])
                                            st.markdown(m_html, unsafe_allow_html=True)
                                        else:
                                            st.caption("No matching required skills.")
                                    with col_mis:
                                        st.write("**Missing Required Skills:**")
                                        if match["missing_skills"]:
                                            mg_html = "".join([f'<span class="tag-badge tag-missing">{s}</span>' for s in match["missing_skills"]])
                                            st.markdown(mg_html, unsafe_allow_html=True)
                                        else:
                                            st.success("Perfect skill overlap! No missing required skills.")
                                            
                            # Expanders for other jobs
                            if len(matches) > 3:
                                with st.expander("Show Other Job Openings"):
                                    for idx, match in enumerate(matches[3:]):
                                        st.markdown(f"**{match['job_title']}** ({match['match_score']}% Match)")
                                        st.write(match['why_recommended'])
                                        st.markdown("---")
                        else:
                            st.write("No job match details available.")
                            
                    # Tab 3: 4-Week Study Plan & Roadmap
                    with tab_roadmap:
                        st.markdown("### Customized Weekly Learning Roadmap")
                        if matches:
                            # Choose job for roadmap
                            target_job = st.selectbox(
                                "Select Target Job to Generate Roadmap",
                                [m["job_title"] for m in matches],
                                key="roadmap_job_select"
                            )
                            
                            # Find job info
                            selected_match = next(m for m in matches if m["job_title"] == target_job)
                            
                            # Layout with gap donut chart on left and detailed roadmap on right
                            col_gap, col_map = st.columns([1, 2])
                            
                            with col_gap:
                                fig_donut = plot_skill_gap(
                                    selected_match["matched_skills"], 
                                    selected_match["missing_skills"], 
                                    target_job
                                )
                                st.plotly_chart(fig_donut, use_container_width=True)
                                
                            with col_map:
                                roadmap_md = generate_weekly_roadmap(
                                    target_job,
                                    selected_match["missing_skills"]
                                )
                                st.markdown(roadmap_md)
                                
                                # Add download button for the personalized roadmap
                                st.download_button(
                                    label="Download Study Plan (Markdown)",
                                    data=roadmap_md,
                                    file_name=f"{contact_info.get('name', 'candidate')}_{target_job.replace(' ', '_')}_roadmap.md",
                                    mime="text/markdown"
                                )
                        else:
                            st.write("No recommendations to map.")
                            
                    # Tab 4: Download Evaluation Report
                    with tab_report:
                        st.markdown("### Generate and Download Analysis Report")
                        st.write("Extract a comprehensive evaluation report including your profile info, skills found, missing categories, top recommended positions, and your 4-week study plan.")
                        if matches:
                            report_target_job = st.selectbox(
                                "Select Target Job for Report Roadmap",
                                [m["job_title"] for m in matches],
                                key="report_job_select"
                            )
                            
                            # Find matching details
                            report_match = next(m for m in matches if m["job_title"] == report_target_job)
                            
                            # Generate 4-week roadmap markdown
                            report_roadmap_md = generate_weekly_roadmap(
                                report_target_job,
                                report_match["missing_skills"]
                            )
                            
                            # Generate HTML report
                            html_report = generate_html_report(
                                filename,
                                contact_info,
                                total_skills_found,
                                extracted_skills,
                                missing_categories,
                                matches,
                                report_target_job,
                                report_roadmap_md
                            )
                            
                            st.success("Report successfully generated!")
                            
                            col_dl1, col_dl2 = st.columns(2)
                            with col_dl1:
                                st.download_button(
                                    label="📥 Download HTML Report (Print to PDF)",
                                    data=html_report,
                                    file_name=f"talentlens_report_{contact_info.get('name', 'candidate').lower().replace(' ', '_')}.html",
                                    mime="text/html"
                                )
                            with col_dl2:
                                st.info("💡 **Tip:** After downloading and opening the report in your browser, press **Ctrl+P** (Windows) or **Cmd+P** (Mac) and choose **Save as PDF** to generate a perfect PDF report!")
                        else:
                            st.write("No recommendations available to generate report.")
                            
                    # Tab 5: Raw & Cleaned Text Preview
                    with tab_raw:
                        st.markdown("### Text Preview")
                        col_raw_p, col_clean_p = st.columns(2)
                        with col_raw_p:
                            st.markdown("#### Raw Extracted Text")
                            st.text_area("Raw Text", raw_text, height=400)
                        with col_clean_p:
                            st.markdown("#### Cleaned Text")
                            st.text_area("Cleaned Text (preserving C++, C#, .NET)", cleaned_text, height=400)
                        
                except Exception as e:
                    st.error(f"Error analyzing resume: {str(e)}")
                    logger.exception("Error processing uploaded resume file")

# ----------------- JOB ROLES & ROADMAPS -----------------
elif navigation == "💼 Job Roles & Roadmaps":
    st.markdown('<h1 class="main-header">💼 Job Directory & Learning Roadmaps</h1>', unsafe_allow_html=True)
    st.markdown('<div class="subheader">Browse job descriptions, baseline qualifications, and step-by-step training paths.</div>', unsafe_allow_html=True)
    
    # Load roles from job_roles.csv dynamically for Module 4/5 compatibility
    jobs_csv_path = os.path.join(DATA_DIR, "job_roles.csv")
    job_roles = job_matcher.load_job_roles(jobs_csv_path)
    
    if not job_roles:
        st.info("No job roles exist in the database. Head to the 'Admin Settings' panel to create new profiles.")
    else:
        selected_job_title = st.selectbox(
            "Select Job Position",
            [job["title"] for job in job_roles]
        )
        
        selected_job = next(job for job in job_roles if job["title"] == selected_job_title)
        
        st.markdown(f"## {selected_job['title']}")
        st.write(selected_job["description"])
        
        st.markdown("### Required Baseline Skills")
        req_skills_html = "".join([f'<span class="tag-badge tag-neutral">{s}</span>' for s in selected_job["required_skills"]])
        st.markdown(req_skills_html, unsafe_allow_html=True)
        
        if selected_job["preferred_skills"]:
            st.markdown("### Preferred Additional Skills")
            pref_skills_html = "".join([f'<span class="tag-badge tag-neutral">{s}</span>' for s in selected_job["preferred_skills"]])
            st.markdown(pref_skills_html, unsafe_allow_html=True)
            
        st.markdown("---")
        st.markdown("### 🏆 Personalized 4-Week Career Milestones")
        
        # Call generate_weekly_roadmap dynamically to represent detailed milestones
        roadmap_md = generate_weekly_roadmap(selected_job["title"], selected_job["required_skills"])
        st.markdown(roadmap_md)

# ----------------- DATABASE DASHBOARD -----------------
elif navigation == "📊 Database Dashboard":
    st.markdown('<h1 class="main-header">📊 Talent Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<div class="subheader">Overview of analyzed resumes, extracted skill distributions, and usage history.</div>', unsafe_allow_html=True)
    
    history = get_analysis_history()
    
    if not history:
        st.info("No resume analysis records found in the database. Run analyses on the 'Resume Analyzer' tab to generate logs.")
    else:
        # High-level Metrics
        total_analyzed = len(history)
        
        # Calculate average match score
        all_scores = []
        for record in history:
            match_results = record.get("match_results", [])
            if match_results:
                all_scores.append(match_results[0]["match_score"]) # Score of top match
        avg_match = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0
        
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown(
                f"<div class='metric-box'><div class='metric-num'>{total_analyzed}</div>"
                f"<div class='metric-label'>Total Resumes Analyzed</div></div>",
                unsafe_allow_html=True
            )
        with col_m2:
            st.markdown(
                f"<div class='metric-box'><div class='metric-num'>{avg_match}%</div>"
                f"<div class='metric-label'>Average Top Match Score</div></div>",
                unsafe_allow_html=True
            )
            
        st.markdown("---")
        
        # Visual charts
        col_chart1, col_chart2 = st.columns([1, 1])
        
        with col_chart1:
            fig_skills = plot_top_skills(history)
            st.plotly_chart(fig_skills, use_container_width=True)
            
        with col_chart2:
            fig_activity = plot_upload_activity(history)
            st.plotly_chart(fig_activity, use_container_width=True)
            
        st.markdown("---")
        
        # History Table
        st.markdown("### Detailed Upload Log")
        
        # Format logs for DataFrame displaying
        log_data = []
        for item in history:
            top_match = item["match_results"][0]["job_title"] if item["match_results"] else "N/A"
            top_score = f"{item['match_results'][0]['match_score']}%" if item["match_results"] else "N/A"
            
            log_data.append({
                "ID": item["id"],
                "Timestamp": item["uploaded_at"],
                "File Name": item["filename"],
                "Candidate Name": item["candidate_name"],
                "Email": item["email"],
                "Top Match": top_match,
                "Match Score": top_score
            })
            
        st.dataframe(log_data, use_container_width=True)
        
        # History Operations
        st.markdown("#### Database Maintenance")
        col_act1, col_act2 = st.columns([1, 4])
        
        with col_act1:
            if st.button("🗑️ Clear All History", type="secondary"):
                if clear_history():
                    st.success("Cleared entire analysis history.")
                    st.rerun()
                else:
                    st.error("Failed to clear database logs.")
        with col_act2:
            delete_id = st.number_input("Delete single log by ID", min_value=1, step=1)
            if st.button("Delete Log Row"):
                if delete_analysis(int(delete_id)):
                    st.success(f"Row {delete_id} deleted successfully.")
                    st.rerun()
                else:
                    st.error(f"Row {delete_id} does not exist.")

# ----------------- ADMIN SETTINGS -----------------
elif navigation == "⚙️ Admin Settings":
    st.markdown('<h1 class="main-header">⚙️ System Administrative Control</h1>', unsafe_allow_html=True)
    st.markdown('<div class="subheader">Define custom job roles, modify skill keywords, or customize baseline roadmap resources.</div>', unsafe_allow_html=True)
    
    st.markdown("### Add New Custom Job Profile")
    
    with st.form("new_job_role_form"):
        title = st.text_input("Job Role Title", placeholder="e.g., Cloud Security Architect")
        description = st.text_area("Job Role Description", placeholder="e.g., Manage, orchestrate, and audit cloud security baselines...")
        
        required_skills_raw = st.text_input(
            "Required Skills (Comma separated list)", 
            placeholder="e.g., aws, python, linux, terraform, docker"
        )
        
        preferred_skills_raw = st.text_input(
            "Preferred Skills (Comma separated list)", 
            placeholder="e.g., kubernetes, gcp, ansible"
        )
        
        submit_btn = st.form_submit_button("Create Job Profile")
        
        if submit_btn:
            if not title or not description or not required_skills_raw:
                st.error("Please fill in the Job Title, Description, and Required Skills fields.")
            else:
                # Format required/preferred skills list
                req_skills = [s.strip().lower() for s in required_skills_raw.split(",") if s.strip()]
                pref_skills = [s.strip().lower() for s in preferred_skills_raw.split(",") if s.strip()]
                
                # Append to job_roles.csv directly to expand the matching dataset
                jobs_csv_path = os.path.join(DATA_DIR, "job_roles.csv")
                try:
                    with open(jobs_csv_path, mode="a", encoding="utf-8", newline="") as f:
                        writer = csv.writer(f)
                        writer.writerow([
                            title,
                            ", ".join(req_skills),
                            ", ".join(pref_skills),
                            description
                        ])
                    st.success(f"Successfully added custom job profile: {title} to job_roles.csv!")
                except Exception as e:
                    st.error(f"Failed to append to dataset: {str(e)}")
