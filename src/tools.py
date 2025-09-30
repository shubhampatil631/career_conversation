import os
import json
import re
import docx
import pdfplumber
from typing import Dict, Any
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv(override=True)
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError("GOOGLE_API_KEY not found in environment!")

openai = OpenAI(
    api_key=API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

QUESTION_DIFFICULTY = [
    ("easy", 20),
    ("easy", 20),
    ("medium", 60),
    ("medium", 60),
    ("hard", 120),
    ("hard", 120),
]

CANDIDATES_FILE = "src/data/candidates.json"
candidates: Dict[str, Dict[str, Any]] = {}


def save_candidates_to_file():
    os.makedirs(os.path.dirname(CANDIDATES_FILE), exist_ok=True)
    with open(CANDIDATES_FILE, "w", encoding="utf-8") as f:
        json.dump(list(candidates.values()), f, ensure_ascii=False, indent=4)


def load_candidates_from_file():
    if os.path.exists(CANDIDATES_FILE):
        try:
            with open(CANDIDATES_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    loaded_candidates = json.loads(content)
                    for c in loaded_candidates:
                        candidates[c["id"]] = c
        except Exception as e:
            print("Error loading candidates:", e)


def parse_resume(file):
    try:
        file.file.seek(0)
    except Exception:
        pass

    filename = (file.filename or "").lower()
    text = ""

    if filename.endswith(".pdf") or file.content_type == "application/pdf":
        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    elif filename.endswith(".docx") or file.content_type in (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ):
        doc = docx.Document(file.file)
        text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
    else:
        raise ValueError("Invalid file type. Only PDF or DOCX allowed.")

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    phone_match = re.search(r"(\+?\d[\d\s-]{7,15}\d)", text)
    email = email_match.group(0).strip() if email_match else None
    phone = re.sub(r"\D", "", phone_match.group(0)) if phone_match else None

    name = None
    for line in lines[:15]:
        lowered = line.lower()
        if email and email in line:
            continue
        if phone and re.sub(r"\D", "", line) == phone:
            continue
        if any(k in lowered for k in ["developer", "engineer", "cse", "btech", "mtech", "resume", "curriculum"]):
            continue
        name = line.split("|")[0].strip() if "|" in line else line
        break

    education, experience, projects = [], [], []
    current_section = None
    for line in lines:
        line_lower = line.lower()
        if "education" in line_lower:
            current_section = "education"
            continue
        elif "experience" in line_lower or "work experience" in line_lower:
            current_section = "experience"
            continue
        elif "project" in line_lower:
            current_section = "projects"
            continue

        if current_section == "education":
            education.append(line)
        elif current_section == "experience":
            experience.append(line)
        elif current_section == "projects":
            projects.append(line)

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "education": education,
        "experience": experience,
        "projects": projects,
    }
