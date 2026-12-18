import os
import csv
import logging
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_job_roles(csv_path: str) -> list:
    """
    Loads job roles from the CSV file.
    
    :param csv_path: Path to data/job_roles.csv.
    :return: List of dicts representing job roles.
    """
    job_roles = []
    if not os.path.exists(csv_path):
        logger.error(f"Job roles CSV not found at: {csv_path}")
        return []
        
    try:
        with open(csv_path, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                title = row.get("Job Title", "").strip()
                req_skills = [s.strip().lower() for s in row.get("Required Skills", "").split(",") if s.strip()]
                pref_skills = [s.strip().lower() for s in row.get("Preferred Skills", "").split(",") if s.strip()]
                description = row.get("Description", "").strip()
                
                if title:
                    job_roles.append({
                        "title": title,
                        "required_skills": req_skills,
                        "preferred_skills": pref_skills,
                        "description": description
                    })
        return job_roles
    except Exception as e:
        logger.error(f"Error loading job roles: {str(e)}")
        return []

def generate_recommendation_reason(matched_skills: list, missing_skills: list, score: float, title: str) -> str:
    """
    Generates a human-readable explanation for why a job role is recommended.
    """
    if score >= 75:
        reason = f"Excellent fit! You possess almost all core skills ({', '.join(matched_skills[:4])}) required for this role."
    elif score >= 40:
        reason = f"Good match. You have key skills like {', '.join(matched_skills[:3])}. Acquiring {', '.join(missing_skills[:2])} would make you a highly competitive candidate."
    elif score > 10:
        reason = f"Partial match. You have some foundational skills like {', '.join(matched_skills[:2])}, but you should focus on learning core requirements like {', '.join(missing_skills[:3])}."
    else:
        reason = f"Low overlap. We recommend starting with a learning path for core requirements like {', '.join(missing_skills[:3])} if you're interested in transitioning to this field."
        
    return reason

def match_candidate_to_jobs(candidate_skills: list, csv_path: str) -> list:
    """
    Matches the candidate's skills against all job roles using TF-IDF and Cosine Similarity.
    
    :param candidate_skills: List of lowercase extracted skills.
    :param csv_path: Path to the job roles CSV.
    :return: List of match result dicts, sorted by score in descending order.
    """
    job_roles = load_job_roles(csv_path)
    if not job_roles or not candidate_skills:
        return []
        
    results = []
    candidate_skills_str = " ".join(candidate_skills)
    
    for job in job_roles:
        # Combine required and preferred skills for the job profile string
        job_skills = job["required_skills"] + job["preferred_skills"]
        job_skills_str = " ".join(job_skills)
        
        # Calculate Cosine Similarity using TF-IDF
        try:
            vectorizer = TfidfVectorizer()
            tfidf_matrix = vectorizer.fit_transform([candidate_skills_str, job_skills_str])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            # Convert to percentage
            match_score = float(similarity) * 100.0
        except ValueError:
            # Vocabulary is empty or inputs are empty
            match_score = 0.0
            
        # Determine matching and missing skills (specifically matching against required skills)
        matched = [s for s in job["required_skills"] if s in candidate_skills]
        missing = [s for s in job["required_skills"] if s not in candidate_skills]
        
        reason = generate_recommendation_reason(matched, missing, match_score, job["title"])
        
        results.append({
            "job_title": job["title"],
            "description": job["description"],
            "match_score": round(match_score, 1),
            "matched_skills": sorted(matched),
            "missing_skills": sorted(missing),
            "why_recommended": reason
        })
        
    # Sort by match score in descending order
    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results
