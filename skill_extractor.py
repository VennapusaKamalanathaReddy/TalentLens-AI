import os
import csv
import logging
import spacy
from spacy.matcher import PhraseMatcher

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cache for spaCy model
_nlp = None

def get_spacy_model():
    """
    Loads and caches the en_core_web_sm spaCy model, downloading it if not present.
    """
    global _nlp
    if _nlp is None:
        model_name = "en_core_web_sm"
        try:
            _nlp = spacy.load(model_name)
        except OSError:
            logger.info(f"spaCy model '{model_name}' not found. Downloading...")
            from spacy.cli import download
            try:
                download(model_name)
                _nlp = spacy.load(model_name)
            except Exception as e:
                logger.error(f"Failed to download spaCy model: {str(e)}")
                # Fallback to a blank English model
                _nlp = spacy.blank("en")
    return _nlp

def load_skills_dictionary(csv_path: str) -> dict:
    """
    Loads the skills dictionary from a CSV file.
    
    :param csv_path: Path to data/skill_dictionary.csv.
    :return: A dictionary mapping Category -> list of lowercase skills.
    """
    skill_dict = {}
    if not os.path.exists(csv_path):
        logger.error(f"Skill dictionary CSV not found at: {csv_path}")
        return {}
        
    try:
        with open(csv_path, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                category = row.get("Category", "").strip()
                skill = row.get("Skill", "").strip().lower()
                
                if category and skill:
                    if category not in skill_dict:
                        skill_dict[category] = []
                    if skill not in skill_dict[category]:
                        skill_dict[category].append(skill)
        return skill_dict
    except Exception as e:
        logger.error(f"Error reading skill dictionary CSV: {str(e)}")
        return {}

def extract_skills_from_text(text: str, csv_path: str) -> dict:
    """
    Scans the cleaned text for matching skills from the skill dictionary.
    
    :param text: Cleaned resume text.
    :param csv_path: Path to the skill dictionary CSV.
    :return: A dictionary containing skills found, category groups, missing categories, and count.
    """
    skill_vocab = load_skills_dictionary(csv_path)
    if not skill_vocab:
        return {
            "total_skills_found": 0,
            "skills_by_category": {},
            "missing_categories": [],
            "flat_skills": []
        }
        
    nlp = get_spacy_model()
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    
    # Register patterns for each category in PhraseMatcher
    for category, skills in skill_vocab.items():
        patterns = [nlp.make_doc(s) for s in skills]
        matcher.add(category, patterns)
        
    doc = nlp(text)
    matches = matcher(doc)
    
    # Track matches
    matched_skills = {category: set() for category in skill_vocab.keys()}
    flat_matched = set()
    
    for match_id, start, end in matches:
        category = nlp.vocab.strings[match_id]
        span = doc[start:end]
        skill_name = span.text.lower().strip()
        matched_skills[category].add(skill_name)
        flat_matched.add(skill_name)
        
    # Format categories and find missing ones
    skills_by_category = {}
    missing_categories = []
    
    for category in skill_vocab.keys():
        skills_set = matched_skills[category]
        if skills_set:
            skills_by_category[category] = sorted(list(skills_set))
        else:
            missing_categories.append(category)
            
    return {
        "total_skills_found": len(flat_matched),
        "skills_by_category": skills_by_category,
        "missing_categories": sorted(missing_categories),
        "flat_skills": sorted(list(flat_matched))
    }
