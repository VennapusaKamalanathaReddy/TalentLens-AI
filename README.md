# TalentLens AI: Resume Analyzer & Job Recommendation System

TalentLens AI is a production-ready, NLP-powered Resume Analyzer and Job Recommendation System built using Python, spaCy, scikit-learn, and Streamlit. This application parses PDF and DOCX resumes, extracts key contact information and technical skills, evaluates job fit rankings across 10 standard roles using TF-IDF and Cosine Similarity, and charts structured 4-week learning roadmaps to bridge skill gaps.

---

## 🏗️ Project Architecture

The system is designed with a modular model-view-controller style architecture:

```mermaid
graph TD
    A[User Uploads Resume: PDF/DOCX] --> B[resume_parser.py]
    B -->|Raw Text| C[text_cleaner.py]
    B -->|Raw Text| D[src/skills_extractor.py: extract_contact_info]
    C -->|Cleaned Text| E[skill_extractor.py: extract_skills_from_text]
    E -->|Extracted Skills| F[job_matcher.py: TF-IDF Cosine Similarity]
    D -->|Contact Info| G[src/database.py: Save Analysis Row]
    F -->|Match Score & Gaps| G
    G --> H[Streamlit UI app.py: Charts & Report Generator]
```

1. **Parser & Cleaner**: Standardized parsing wrappers decode binary files, passing raw text to the cleaner which normalizes formatting while preserving C++, C#, and .NET.
2. **Skill Extraction**: spaCy `PhraseMatcher` checks text against a dictionary of 150+ categorized skills.
3. **Job Matcher**: scikit-learn's TF-IDF Vectorizer constructs frequency representations of candidate skills and compares them to 10 standard profiles in `data/job_roles.csv` using Cosine Similarity.
4. **Roadmap Planner**: Categorizes missing skills into a structured 4-week learning path.
5. **Database / History**: SQLite persists upload metadata, contact info, and rankings.

---

## 📂 Project Directory Structure

```
AI Resume Analyzer/
├── app.py                  # Main Streamlit Dashboard Application
├── requirements.txt        # Package dependencies list
├── .gitignore              # Files ignored by Git
├── README.md               # Documentation and usage guide
├── resume_parser.py        # PDF & DOCX text parser (Module 1 & 2)
├── text_cleaner.py         # Text cleaning and keyword preservation (Module 2)
├── skill_extractor.py      # spaCy vocabulary phrase extractor (Module 3)
├── job_matcher.py          # TF-IDF Cosine Similarity rank matcher (Module 4)
├── config/
│   ├── __init__.py
│   └── settings.py         # Configuration settings & fallback details
├── src/
│   ├── __init__.py
│   ├── parser.py           # Supporting text extraction utils
│   ├── skills_extractor.py # NER helper for emails, phone numbers, and names
│   ├── matcher.py          # Backward compatible score calculator
│   ├── database.py         # SQLite connection, creation, and seeding
│   ├── visualizer.py       # Plotly charts (radar, bar, gauges)
│   ├── roadmap_generator.py# Customized study plan formatters
│   └── report_generator.py # HTML to PDF document builders (Module 5)
├── data/
│   ├── skill_dictionary.csv# Core 150+ skill keywords list
│   ├── job_roles.csv       # 10 default job descriptions
│   └── resume_analyzer.db  # Persisted SQLite database
├── tests/
│   ├── __init__.py
│   ├── test_parser.py      # Pytest suites (20+ tests)
│   ├── test_text_cleaner.py
│   ├── test_skill_extractor.py
│   └── test_job_matcher.py
└── reports/                # Folder location for exported reports
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher installed on your system.

### 1. Clone/Copy Project
Change directory to the project folder:
```bash
cd "AI Resume Analyzer"
```

### 2. Install Dependencies
Install packages listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 3. Install spaCy Language Model
Download the small English model:
```bash
python -m spacy download en_core_web_sm
```
*Note: If pip is not in your global system PATH, you can run:*
```bash
python -m pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

### 4. Run the Streamlit Dashboard
```bash
streamlit run app.py
```

---

## 📘 Detailed Usage Guide

### 📁 Resume Analyzer Tab
1. Select **📁 Resume Analyzer** in the sidebar.
2. Drag and drop a `.pdf` or `.docx` resume.
3. Once parsed, check the candidate details (extracted name, email, phone, and links).
4. Review the extracted skills, organized into Programming Languages, DevOps, Databases, etc.
5. In **Compatibility Overview**, check the radial gauge displaying your top match, the horizontal rankings comparison chart, and the detailed Top 3 breakdown showing matching/missing requirements.
6. Under **4-Week Roadmap**, pick your target job to review your week-by-week study plan. Click **Download Study Plan** to export a Markdown file.
7. Under **Evaluation Report**, click **📥 Download HTML Report** to save a local report file. Open the file in any browser and press **Ctrl+P** to save it as a high-quality PDF report.

### 💼 Job Roles & Roadmaps Tab
Browse predefined baseline jobs (Data Analyst, DevOps Engineer, etc.), viewing descriptions, baseline required skills, and core milestone project guidelines.

### 📊 Database Dashboard Tab
Review system telemetry showing aggregate upload statistics, top matched jobs, and most frequent skills among applicants. Manage or clean logs row-by-week.

### ⚙️ Admin Settings Tab
Add new job roles dynamically by providing titles, requirements, and custom milestone guidelines.

---

## 🧪 Running Automated Tests
The project features 20 unit tests covering edge cases, routing, cleaning, matching, and extraction.
To execute tests, install `pytest` and run:
```bash
pytest tests/
```

---

## 📸 Interface Screenshots Placeholders

Below are mock layout wireframes of the TalentLens AI interface:

#### 1. Main Analysis Dashboard
```
+-------------------------------------------------------------------+
|  [Sidebar Navigation]    |     🎯 TalentLens AI Resume Analyzer   |
|  * Analyzer (Active)     |  +-----------------------------------+ |
|  * Job Roadmaps          |  | [Drag and Drop File Uploader here] | |
|  * Database Log          |  +-----------------------------------+ |
|                          |                                        |
|  [Candidate Metadata]    |  [Top Job Match Gauge]                 |
|  Jane Doe                |        /=======\                       |
|  jane.doe@email.com      |       /   82%   \   Python Developer   |
|  +1-555-019-2834         |       |_________|                      |
|  GitHub | LinkedIn       |                                        |
+-------------------------------------------------------------------+
```

#### 2. Weekly Roadmap Tab
```
+-------------------------------------------------------------------+
|  [Tabs: Extracted Skills | Compatibility | 4-Week Roadmap (Active)]|
|                                                                   |
|   📅 4-Week Study Plan: Python Developer                          |
|   ==============================================================  |
|   * Week 1: Foundations & Core Setup                              |
|     - Target: Learn Python, Git                                   |
|     - Courses: Python for Everybody Specialization                |
|     - Project: Build a local file sorting CLI tool.               |
|                                                                   |
|   * Week 2: Web Frameworks & Databases                            |
|     - Target: Learn Django, PostgreSQL                            |
|     - Courses: FastAPI Crash Course                               |
|     - Project: Build a database CRUD system.                      |
+-------------------------------------------------------------------+
```

---

## 🛠️ Technologies Used

- **Streamlit**: Python web application library for building interactive, responsive user interfaces.
- **spaCy**: Industrial-strength Natural Language Processing library for rule-based phrase matching and named entity recognition.
- **scikit-learn**: Python machine learning framework used for TF-IDF Vectorization and Cosine Similarity calculation.
- **python-docx**: Library for reading, extracting, and parsing paragraphs and table text from DOCX resume files.
- **pypdf**: Light-weight, zero-dependency library to extract text contents from PDF resumes.
- **Pandas & NumPy**: Core data manipulation and mathematical utilities for array operations and dataset processing.
- **Plotly**: Rich data visualization framework to render interactive radar, horizontal bar, radial gauge, and donut charts.
- **SQLite**: Serverless relational database engine integrated in standard library to persist telemetry and resume history.

---

## 🚀 Future Enhancements

1. **Large Language Model (LLM) Integration**: Integrate local or API-based LLMs (e.g. OpenAI GPT-4, Google Gemini, Ollama Llama 3) for deep semantic explanation and interactive cover letter generation.
2. **Deep Career Pathing**: Expand the learning roadmaps to cover 6-month timelines with localized job market salary charts and direct job board links (LinkedIn, Indeed APIs).
3. **Advanced PDF Extraction**: Incorporate OCR (e.g., Tesseract or PyMuPDF) to successfully parse scanned resumes and highly styled double-column graphics templates.
4. **Multi-User Role Authentication**: Support OAuth2 login, secure multi-tenant workspaces, and enterprise recruiter screening dashboards.

