import os
import io
import logging
import re
import spacy
from pypdf import PdfReader
import docx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_text_from_pdf(file_input) -> str:
    """
    Extracts text content from a PDF file.
    :param file_input: A file path string or a file-like binary stream.
    :return: Extracted text as a string.
    """
    text = []
    try:
        if isinstance(file_input, bytes):
            file_input = io.BytesIO(file_input)
        reader = PdfReader(file_input)
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
            else:
                logger.warning(f"No text extracted from page {i+1}")
        return "\n".join(text)
    except Exception as e:
        logger.error(f"Error parsing PDF: {str(e)}")
        raise IOError(f"Failed to extract text from PDF: {str(e)}")

def extract_text_from_docx(file_input) -> str:
    """
    Extracts text content from a DOCX file.
    :param file_input: A file path string or a file-like binary stream.
    :return: Extracted text as a string.
    """
    try:
        # If input is bytes, wrap it in BytesIO
        if isinstance(file_input, bytes):
            file_input = io.BytesIO(file_input)
            
        doc = docx.Document(file_input)
        text_parts = []
        
        # Extract from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Extract from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    text_parts.append(" | ".join(row_text))
                    
        return "\n".join(text_parts)
    except Exception as e:
        logger.error(f"Error parsing DOCX: {str(e)}")
        raise IOError(f"Failed to extract text from DOCX: {str(e)}")

def extract_text(file_input, filename: str) -> str:
    """
    Detects the file type based on the filename and extracts its text.
    :param file_input: A file path string, bytes, or file-like binary stream.
    :param filename: The name of the file (including extension).
    :return: Extracted text as a string.
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_input)
    elif ext in [".docx", ".doc"]:
        return extract_text_from_docx(file_input)
    else:
        raise ValueError(f"Unsupported file format: {ext}. Only PDF and DOCX are supported.")

# Cache for spaCy model
_nlp = None

def get_spacy_model():
    """
    Loads and caches the spaCy language model.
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
                _nlp = spacy.blank("en")
    return _nlp

def extract_contact_info(text: str) -> dict:
    """
    Extracts name, email, phone number, and social links (GitHub, LinkedIn) from text.
    """
    info = {
        "name": "Unknown Candidate",
        "email": "",
        "phone": "",
        "github": "",
        "linkedin": ""
    }
    
    if not text:
        return info
        
    # 1. Email Extraction
    email_pattern = r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"
    emails = re.findall(email_pattern, text)
    if emails:
        info["email"] = emails[0]
        
    # 2. Phone Extraction
    phone_pattern = r"\+?\(?\b\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}\b"
    phones = re.findall(phone_pattern, text)
    valid_phones = [p for p in phones if len(re.sub(r"\D", "", p)) >= 10]
    if valid_phones:
        info["phone"] = valid_phones[0]
    elif phones:
        info["phone"] = phones[0]

    # 3. Social Links Extraction
    github_pattern = r"(github\.com/[a-zA-Z0-9_-]+)"
    linkedin_pattern = r"(linkedin\.com/in/[a-zA-Z0-9_-]+)"
    
    github_match = re.search(github_pattern, text, re.IGNORECASE)
    if github_match:
        info["github"] = "https://" + github_match.group(1)
        
    linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
    if linkedin_match:
        info["linkedin"] = "https://" + linkedin_match.group(1)

    # 4. Name Extraction
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if lines:
        nlp = get_spacy_model()
        first_few_lines = " ".join(lines[:3])
        doc = nlp(first_few_lines)
        
        names = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
        
        cleaned_names = []
        for name in names:
            name_clean = re.sub(r"[^\w\s-]", "", name).strip()
            if len(name_clean.split()) >= 2 and not any(char.isdigit() for char in name_clean):
                cleaned_names.append(name_clean)
                
        if cleaned_names:
            info["name"] = cleaned_names[0]
        else:
            candidate_line = lines[0]
            if len(candidate_line) <= 50 and not any(kw in candidate_line.lower() for kw in ["resume", "cv", "curriculum"]):
                info["name"] = re.sub(r"[^\w\s-]", "", candidate_line).strip()
                
    return info

