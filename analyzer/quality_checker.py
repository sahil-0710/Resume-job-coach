
import re


def check_quality(resume):
    issues = []
    sections = resume["sections"]
    text = resume["raw_text"]

    required_sections = [
        "education", "experience", "skills", "projects"
    ]

    for section in required_sections:
        if not sections.get(section):
            issues.append({
                "issue": f"Missing {section.title()} section",
                "severity": "High",
                "advice": f"Add a clearly labelled {section.title()} section if applicable."
            })

    if len(text.split()) > 900:
        issues.append({
            "issue": "Resume may be too long",
            "severity": "Medium",
            "advice": "Review unnecessary details and keep relevant information."
        })

    if len(text.split()) < 100:
        issues.append({
            "issue": "Resume contains very little information",
            "severity": "Medium",
            "advice": "Add relevant education, projects, skills and experience."
        })

    if len(re.findall(r"\b(19|20)\d{2}\b", text)) == 0:
        issues.append({
            "issue": "No clear dates found",
            "severity": "Medium",
            "advice": "Add genuine dates to education, projects and employment."
        })

    bullet_lines = [
        line for line in text.splitlines()
        if line.strip().startswith(("-", "*", "•"))
    ]

    if len(bullet_lines) < 2:
        issues.append({
            "issue": "Few or no bullet points",
            "severity": "Medium",
            "advice": "Use concise bullet points to explain your work."
        })

    vague_words = [
        "hardworking", "good knowledge", "responsible for",
        "worked on", "helped with", "passionate"
    ]

    for word in vague_words:
        if word in text.lower():
            issues.append({
                "issue": f"Vague wording: '{word}'",
                "severity": "Low",
                "advice": "Replace vague wording with a specific, truthful explanation of your contribution."
            })

    paragraphs = [
        p for p in text.split("\n")
        if len(p.split()) > 65
    ]

    if paragraphs:
        issues.append({
            "issue": "Long paragraphs detected",
            "severity": "Medium",
            "advice": "Break long paragraphs into shorter, readable bullet points."
        })

    return issues
