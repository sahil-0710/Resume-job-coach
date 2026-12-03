
import re

SECTION_NAMES = {
    "education": ["education", "academic background", "qualifications"],
    "experience": ["experience", "work experience", "employment", "internship"],
    "skills": ["skills", "technical skills", "core competencies"],
    "projects": ["projects", "academic projects", "personal projects"],
    "certifications": ["certifications", "certificates"],
    "achievements": ["achievements", "awards", "accomplishments"]
}


def parse_resume(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    sections = {key: [] for key in SECTION_NAMES}
    current_section = None

    for line in lines:
        normalized = re.sub(r"[:\s]+$", "", line.lower()).strip()

        found = None
        for section, headings in SECTION_NAMES.items():
            if normalized in headings:
                found = section
                break

        if found:
            current_section = found
            continue

        if current_section:
            sections[current_section].append(line)

    emails = re.findall(
        r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", text
    )

    phones = re.findall(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)", text
    )

    dates = re.findall(
        r"\b(?:19|20)\d{2}\b|\bPresent\b",
        text,
        flags=re.IGNORECASE
    )

    return {
        "name": lines[0] if lines else "",
        "email": emails[0] if emails else "",
        "phone": phones[0] if phones else "",
        "sections": sections,
        "dates": list(dict.fromkeys(dates)),
        "raw_text": text
    }
