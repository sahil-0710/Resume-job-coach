
import re

SKILLS = [
    "python", "java", "javascript", "html", "css",
    "flask", "django", "react", "node.js",
    "sql", "mysql", "postgresql", "mongodb",
    "excel", "power bi", "tableau",
    "machine learning", "data analysis",
    "pandas", "numpy", "scikit-learn",
    "git", "github", "docker", "aws",
    "communication", "teamwork",
    "problem solving", "data visualization",
    "rest api", "api development",
    "c", "c++", "linux"
]


def find_skills(text):
    text_lower = text.lower()
    found = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, text_lower):
            found.append(skill)

    return found


def extract_section(text, headings):
    lines = text.splitlines()
    active = False
    result = []

    for line in lines:
        clean = line.strip().lower().rstrip(":")

        if any(clean == h for h in headings):
            active = True
            continue

        if active:
            if clean in [
                "requirements", "qualifications",
                "responsibilities", "preferred skills",
                "required skills", "experience",
                "education", "about the role"
            ]:
                break
            if line.strip():
                result.append(line.strip())

    return result


def parse_job(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    title = lines[0] if lines else "Not specified"

    required = extract_section(text, ["required skills", "requirements"])
    preferred = extract_section(text, ["preferred skills", "nice to have"])
    responsibilities = extract_section(
        text, ["responsibilities", "what you will do"]
    )
    qualifications = extract_section(
        text, ["qualifications", "education"]
    )

    all_skills = find_skills(text)

    required_text = " ".join(required).lower()
    preferred_text = " ".join(preferred).lower()

    required_skills = find_skills(required_text)
    preferred_skills = find_skills(preferred_text)

    # If headings are unavailable, use detected skills as requirements.
    if not required_skills and not preferred_skills:
        required_skills = all_skills

    tools = [
        skill for skill in all_skills
        if skill in [
            "python", "java", "javascript", "flask",
            "django", "react", "node.js", "sql",
            "mysql", "postgresql", "mongodb",
            "excel", "power bi", "tableau",
            "pandas", "numpy", "scikit-learn",
            "git", "github", "docker", "aws",
            "html", "css", "rest api", "linux"
        ]
    ]

    experience = re.findall(
        r"\b\d+\+?\s*(?:years?|yrs?)\b",
        text,
        flags=re.IGNORECASE
    )

    return {
        "title": title,
        "required_skills": list(dict.fromkeys(required_skills)),
        "preferred_skills": list(dict.fromkeys(preferred_skills)),
        "all_skills": all_skills,
        "tools": tools,
        "qualifications": qualifications,
        "experience_requirements": experience,
        "responsibilities": responsibilities
    }
