import io
import re
from typing import Any, Dict, List

from docx import Document
from pypdf import PdfReader

COMMON_SKILLS = [
    "python", "fastapi", "django", "flask", "react", "typescript", "javascript",
    "node.js", "next.js", "langgraph", "langchain", "openai", "llm", "rag",
    "sql", "postgresql", "mysql", "sqlite", "mongodb", "redis", "docker",
    "kubernetes", "aws", "gcp", "azure", "terraform", "git", "github actions",
    "ci/cd", "tailwind", "html", "css", "rest api", "graphql", "microservices",
    "machine learning", "deep learning", "pytorch", "tensorflow", "pandas",
    "numpy", "scikit-learn", "data engineering", "airflow", "spark", "linux",
    "agile", "scrum", "product management", "system design", "java", "go", "rust",
    "c++", "c#", ".net", "playwright", "pytest", "jest", "figma",
]


def extract_text_from_upload(filename: str, content: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    if lower.endswith(".docx"):
        doc = Document(io.BytesIO(content))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs).strip()
    # Default: plain text / markdown
    try:
        return content.decode("utf-8").strip()
    except UnicodeDecodeError:
        return content.decode("latin-1", errors="ignore").strip()


def parse_resume_structure(raw_text: str) -> Dict[str, Any]:
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw_text)
    phone_match = re.search(r"(\+?\d[\d\s\-()]{7,}\d)", raw_text)
    linkedin_match = re.search(r"(https?://)?(www\.)?linkedin\.com/in/[A-Za-z0-9_-]+", raw_text, re.I)
    github_match = re.search(r"(https?://)?(www\.)?github\.com/[A-Za-z0-9_-]+", raw_text, re.I)

    lower_text = raw_text.lower()
    detected_skills: List[str] = []
    for skill in COMMON_SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lower_text):
            detected_skills.append(skill.title() if len(skill) > 3 else skill.upper())

    years_matches = re.findall(r"(\d{1,2})\+?\s*(?:years|yrs)\s*(?:of\s*)?(?:experience)?", lower_text)
    estimated_years = max([int(y) for y in years_matches], default=0)

    section_headers = ["summary", "experience", "education", "skills", "projects", "certifications"]
    found_sections = [
        h.title()
        for h in section_headers
        if re.search(rf"(?im)^\s*{h}\b", raw_text)
    ]

    candidate_name = lines[0][:80] if lines else "Candidate"
    if "@" in candidate_name or len(candidate_name.split()) > 6:
        candidate_name = "Candidate"

    word_count = len(re.findall(r"\w+", raw_text))
    quantified_bullets = len(re.findall(r"\b\d+%|\$\d+|\d+x\b|\d+\+?\s*(users|clients|ms|requests|engineers)", lower_text))

    return {
        "name": candidate_name,
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(0).strip() if phone_match else "",
        "linkedin": linkedin_match.group(0) if linkedin_match else "",
        "github": github_match.group(0) if github_match else "",
        "skills": sorted(set(detected_skills)),
        "estimated_years_experience": estimated_years,
        "sections_detected": found_sections,
        "word_count": word_count,
        "quantified_achievements_count": quantified_bullets,
    }
