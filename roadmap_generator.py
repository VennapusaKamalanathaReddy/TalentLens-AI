import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_personalized_roadmap(job_title: str, required_skills: list, missing_skills: list, roadmap_data: dict) -> str:
    """
    Generates a personalized markdown learning roadmap highlighting the candidate's skill gaps.
    
    :param job_title: The name of the target job role.
    :param required_skills: List of all skills required for the job.
    :param missing_skills: List of skills the candidate lacks.
    :param roadmap_data: Predefined roadmap details (levels, resources, projects).
    :return: Markdown formatted string of the personalized roadmap.
    """
    if not roadmap_data:
        return "### No roadmap data available for this position."
        
    missing_set = set([s.lower() for s in missing_skills])
    
    md_content = []
    md_content.append(f"# 🗺️ Personalized Roadmap: {job_title}")
    md_content.append(f"To qualify for the **{job_title}** role, you need to bridge a gap of **{len(missing_skills)} missing skills** out of {len(required_skills)} required skills.\n")
    
    if len(missing_skills) == 0:
        md_content.append("### 🎉 Congratulations! You have all the required skills for this job role!")
        md_content.append("You can proceed to apply or focus on brushing up the advanced sections below to strengthen your application.")
    else:
        # Create a comma-separated list of tags for missing skills
        skill_tags = " ".join([f"`{s}`" for s in missing_skills])
        md_content.append(f"**Target Skills to Learn:** {skill_tags}\n")
        
    md_content.append("---")
    
    # Iterate through roadmap levels: Beginner, Intermediate, Advanced
    for level, details in roadmap_data.items():
        md_content.append(f"## 🏆 Phase: {level}")
        
        # 1. Topics
        md_content.append("### 📚 Key Topics to Learn")
        for topic in details.get("topics", []):
            # Check if this topic matches any of our missing skills
            is_gap = any(skill in topic.lower() for skill in missing_set)
            if is_gap:
                md_content.append(f"- 🔴 **{topic}** *(Focus Area - Skill Gap)*")
            else:
                md_content.append(f"- 🟢 {topic} *(Already Acquired / Familiar)*")
                
        # 2. Resources
        md_content.append("\n### 🔗 Recommended Learning Resources")
        resources = details.get("resources", [])
        if resources:
            for resource in resources:
                md_content.append(f"- [{resource['name']}]({resource['url']})")
        else:
            md_content.append("- *No links registered. Refer to general official documentations.*")
            
        # 3. Project Idea
        project = details.get("project", "")
        if project:
            md_content.append("\n### 🛠️ Hands-on Milestone Project")
            md_content.append(f"> {project}")
            
        md_content.append("\n" + "---" * 10 + "\n")
        
    return "\n".join(md_content)

def generate_weekly_roadmap(job_title: str, missing_skills: list) -> str:
    """
    Generates a personalized 4-week learning roadmap with specific weekly focuses,
    target skills, online courses, practice projects, and industry certifications.
    
    :param job_title: The target job position.
    :param missing_skills: List of skills the candidate is missing.
    :return: Markdown formatted 4-week roadmap study plan.
    """
    if not missing_skills:
        return f"### 🎉 You already possess all the required skills for the **{job_title}** role! No missing skills to map."
        
    md = []
    md.append(f"# 📅 4-Week Study Plan: {job_title}")
    md.append(f"Here is your personalized weekly learning roadmap to bridge the gap of **{len(missing_skills)} missing skills**.\n")
    
    # Initialize weeks structure
    weeks = {
        "Week 1: Foundations & Core Setup": {
            "focus": "Get comfortable with programming syntax, CLI tools, basic scripting, and version control.",
            "skills": [],
            "courses": ["Python for Everybody Specialization (Coursera)", "Git & GitHub Complete Guide (Udemy)"],
            "project": "Create a local command-line script to automate a routine task (e.g., file sorting) and push it to GitHub.",
            "certifications": ["FreeCodeCamp Scientific Computing with Python Certification", "Google IT Support Professional Certificate"]
        },
        "Week 2: Web Frameworks & Databases": {
            "focus": "Learn modern web frameworks, model database schemas, and create RESTful APIs.",
            "skills": [],
            "courses": ["Django or FastAPI Crash Course (YouTube/freeCodeCamp)", "The Complete SQL Bootcamp (Udemy)"],
            "project": "Build a database-backed CRUD application (e.g., contact book or inventory system) using SQL/NoSQL.",
            "certifications": ["PostgreSQL Associate Certification (EDB)", "MongoDB Certified Associate Developer"]
        },
        "Week 3: Advanced Integrations, ML & Cloud": {
            "focus": "Master server orchestration, cloud services, data science tools, and machine learning models.",
            "skills": [],
            "courses": ["AWS Certified Developer Associate (Stephane Maarek / Udemy)", "Machine Learning Specialization (Andrew Ng / Coursera)"],
            "project": "Train a simple ML model or write Dockerfiles to containerize your Week 2 application.",
            "certifications": ["AWS Certified Cloud Practitioner", "TensorFlow Developer Certificate"]
        },
        "Week 4: Deployment, DevOps & Capstone": {
            "focus": "Automate tests, build CI/CD pipelines, deploy, and publish a capstone project.",
            "skills": [],
            "courses": ["DevOps Pre-Requisite Course (KodeKloud)", "GitHub Actions Tutorial (freeCodeCamp)"],
            "project": "Deploy your dockerized app to AWS/GCP, setting up a CI/CD pipeline for automatic staging deployments.",
            "certifications": ["HashiCorp Certified: Terraform Associate", "Kubernetes Certified Application Developer (CKAD)"]
        }
    }
    
    # Categorize missing skills into weeks based on keywords
    foundational_kws = ["python", "java", "javascript", "typescript", "c++", "c#", "go", "golang", "rust", "bash", "shell", "git", "github", "linux", "operating systems", "version control", "html", "css"]
    frameworks_kws = ["django", "fastapi", "flask", "react", "angular", "vue", "node.js", "express", "next.js", "nest.js", "spring boot", "laravel", "asp.net", "sqlite", "postgresql", "postgres", "mysql", "mongodb", "redis", "cassandra", "dynamodb", "sql", "nosql", "web development", "databases"]
    advanced_kws = ["pandas", "numpy", "matplotlib", "seaborn", "plotly", "hadoop", "spark", "scikit-learn", "sklearn", "xgboost", "tensorflow", "pytorch", "keras", "cnn", "rnn", "lstm", "transformers", "nlp", "computer vision", "machine learning", "deep learning", "artificial intelligence", "data science", "aws", "gcp", "azure", "google cloud"]
    
    for skill in missing_skills:
        skill_lower = skill.lower()
        if any(kw in skill_lower for kw in foundational_kws):
            weeks["Week 1: Foundations & Core Setup"]["skills"].append(skill)
        elif any(kw in skill_lower for kw in frameworks_kws):
            weeks["Week 2: Web Frameworks & Databases"]["skills"].append(skill)
        elif any(kw in skill_lower for kw in advanced_kws):
            weeks["Week 3: Advanced Integrations, ML & Cloud"]["skills"].append(skill)
        else:
            weeks["Week 4: Deployment, DevOps & Capstone"]["skills"].append(skill)
            
    # Assemble Markdown
    for week_title, content in weeks.items():
        md.append(f"## 📌 {week_title}")
        md.append(f"**Focus:** {content['focus']}\n")
        
        # Skills to cover
        if content["skills"]:
            skills_bullets = ", ".join([f"`{s}`" for s in content["skills"]])
            md.append(f"🎯 **Target Skills to Learn this Week:** {skills_bullets}\n")
        else:
            md.append("🎯 **Target Skills to Learn this Week:** *No specific skill gaps mapped to this week. Focus on general recommendations below to prepare.*\n")
            
        # Courses
        md.append("### 🎓 Recommended Online Courses")
        for course in content["courses"]:
            md.append(f"- {course}")
            
        # Projects
        md.append(f"\n### 🛠️ Practice Project")
        md.append(f"> {content['project']}")
        
        # Certifications
        md.append("\n### 🏅 Recommended Certifications")
        for cert in content["certifications"]:
            md.append(f"- {cert}")
            
        md.append("\n" + "---" * 10 + "\n")
        
    return "\n".join(md)
