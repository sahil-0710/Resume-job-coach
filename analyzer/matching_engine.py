
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def normalize(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def skill_evidence(skill, resume):
    sections = resume["sections"]
    evidence = []

    for section, lines in sections.items():
        for line in lines:
            if skill in normalize(line):
                evidence.append({
                    "section": section.title(),
                    "text": line
                })

    return evidence


def classify_skill(skill, resume):
    evidence = skill_evidence(skill, resume)

    if not evidence:
        return {
            "skill": skill,
            "status": "Missing",
            "evidence": [],
            "reason": "No supporting evidence found in the resume."
        }

    experience_or_project = any(
        item["section"] in ["Experience", "Projects"]
        for item in evidence
    )

    if experience_or_project:
        return {
            "skill": skill,
            "status": "Strong match",
            "evidence": evidence,
            "reason": "The skill is supported by a project or experience entry."
        }

    return {
        "skill": skill,
        "status": "Partial match",
        "evidence": evidence,
        "reason": "The skill is mentioned, but practical supporting evidence was not found."
    }


def calculate_similarity(resume_text, job_text):
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform([resume_text, job_text])

        score = cosine_similarity(
            matrix[0:1], matrix[1:2]
        )[0][0]

        return round(score * 100)
    except ValueError:
        return 0


def analyze_match(resume, job, quality_issues):
    required = [
        classify_skill(skill, resume)
        for skill in job["required_skills"]
    ]

    preferred = [
        classify_skill(skill, resume)
        for skill in job["preferred_skills"]
    ]

    tools = [
        classify_skill(skill, resume)
        for skill in job["tools"]
    ]

    def group_score(items):
        if not items:
            return 100

        weights = {
            "Strong match": 1,
            "Partial match": 0.5,
            "Missing": 0
        }

        return round(
            sum(weights[x["status"]] for x in items)
            / len(items) * 100
        )

    required_score = group_score(required)
    tools_score = group_score(tools)

    # Compare experience and project text with the responsibilities.
    candidate_text = " ".join(
        resume["sections"]["experience"]
        + resume["sections"]["projects"]
    )

    job_text = " ".join(job["responsibilities"])

    if candidate_text and job_text:
        experience_score = calculate_similarity(
            candidate_text, job_text
        )
    else:
        experience_score = 0

    education_score = (
        100 if resume["sections"]["education"]
        and job["qualifications"] else
        50 if resume["sections"]["education"] else 0
    )

    quality_score = max(0, 100 - len(quality_issues) * 10)

    final_score = round(
        required_score * 0.35
        + tools_score * 0.20
        + experience_score * 0.20
        + education_score * 0.15
        + quality_score * 0.10
    )

    return {
        "overall_score": final_score,
        "breakdown": {
            "required_skills": required_score,
            "tools": tools_score,
            "experience": experience_score,
            "education": education_score,
            "quality": quality_score
        },
        "required_matches": required,
        "preferred_matches": preferred,
        "tool_matches": tools,
        "missing_keywords": [
            item["skill"]
            for item in required + preferred
            if item["status"] == "Missing"
        ]
    }
