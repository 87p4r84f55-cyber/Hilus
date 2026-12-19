import re
import fitz
import docx

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SKILLS = [
    "python", "java", "javascript", "typescript", "react",
    "angular", "node.js", "sql", "mysql", "postgresql",
    "mongodb", "html", "css", "machine learning", "deep learning",
    "data analysis", "data science", "excel", "power bi",
    "tableau", "aws", "azure", "docker", "kubernetes",
    "git", "github", "linux", "communication", "leadership",
    "teamwork", "problem solving", "project management",
    "critical thinking", "time management", "customer service",
    "nursing", "patient care", "clinical assessment",
    "medication administration", "infection control",
    "safeguarding", "documentation", "wound care",
    "healthcare", "first aid", "manual handling"
]


def extract_text(uploaded_file):
    """Extract text from PDF, DOCX or TXT files."""

    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        content = uploaded_file.read()
        document = fitz.open(stream=content, filetype="pdf")
        text = "\n".join(page.get_text() for page in document)
        document.close()
        return text

    elif filename.endswith(".docx"):
        document = docx.Document(uploaded_file)
        return "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

    elif filename.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")

    raise ValueError("Unsupported file format.")


def clean_text(text):
    """Normalize text for comparison."""

    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def find_skills(text):
    """Find known skills using phrase matching."""

    normalized = clean_text(text)
    found = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, normalized):
            found.append(skill)

    return sorted(set(found))


def calculate_similarity(resume_text, job_description):
    """Calculate TF-IDF cosine similarity."""

    documents = [
        clean_text(resume_text),
        clean_text(job_description)
    ]

    if not all(documents):
        return 0

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    try:
        vectors = vectorizer.fit_transform(documents)
        score = cosine_similarity(vectors[0], vectors[1])[0][0]
        return round(float(score) * 100, 2)

    except ValueError:
        return 0


def analyse_resume(resume_text, job_description):
    """Perform complete resume matching analysis."""

    if not resume_text.strip():
        raise ValueError("Resume contains no readable text.")

    if not job_description.strip():
        raise ValueError("Please provide a job description.")

    resume_skills = find_skills(resume_text)
    job_skills = find_skills(job_description)

    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))

    similarity = calculate_similarity(
        resume_text,
        job_description
    )

    if job_skills:
        skill_score = (len(matched) / len(job_skills)) * 100
    else:
        skill_score = similarity

    # Weighted relevance score.
    final_score = round(
        (similarity * 0.60) + (skill_score * 0.40),
        1
    )

    if final_score >= 80:
        category = "Excellent Match"
    elif final_score >= 60:
        category = "Good Match"
    elif final_score >= 40:
        category = "Moderate Match"
    else:
        category = "Low Match"

    recommendations = []

    if missing:
        recommendations.append(
            "Consider adding relevant experience or qualifications "
            "related to: " + ", ".join(missing[:8]) + "."
        )

    if len(resume_text.split()) < 150:
        recommendations.append(
            "Your resume is relatively short. Consider adding "
            "relevant responsibilities, achievements and experience."
        )

    if not re.search(r"\b(experience|worked|responsible|managed)\b",
                     resume_text, re.IGNORECASE):
        recommendations.append(
            "Include clear descriptions of your professional experience."
        )

    if not re.search(r"\b(achieved|improved|increased|reduced|delivered)\b",
                     resume_text, re.IGNORECASE):
        recommendations.append(
            "Add measurable achievements where possible."
        )

    if not recommendations:
        recommendations.append(
            "Your resume contains several relevant skills. "
            "Continue tailoring it to the specific job requirements."
        )

    return {
        "score": final_score,
        "similarity": similarity,
        "skill_score": round(skill_score, 1),
        "category": category,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "recommendations": recommendations,
        "word_count": len(resume_text.split())
    }
