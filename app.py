
from flask import Flask, render_template, request, jsonify
from analyzer.resume_parser import parse_resume
from analyzer.job_parser import parse_job
from analyzer.matching_engine import analyze_match
from analyzer.quality_checker import check_quality

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}

    resume_text = data.get("resume", "").strip()
    job_text = data.get("job", "").strip()

    if not resume_text or not job_text:
        return jsonify({
            "error": "Please provide both resume and job description."
        }), 400

    if len(resume_text) > 50000 or len(job_text) > 30000:
        return jsonify({
            "error": "Input is too long. Please reduce the text."
        }), 400

    resume = parse_resume(resume_text)
    job = parse_job(job_text)

    quality = check_quality(resume)

    result = analyze_match(resume, job, quality)

    result["resume"] = {
        "name": resume["name"],
        "email": resume["email"],
        "phone": resume["phone"],
        "sections": resume["sections"],
        "dates": resume["dates"]
    }

    result["job"] = job
    result["quality_issues"] = quality

    suggestions = []

    for item in result["required_matches"]:
        if item["status"] == "Missing":
            suggestions.append(
                f"{item['skill'].title()} is a genuine gap. "
                "Only add it after gaining relevant practical experience."
            )

        elif item["status"] == "Partial match":
            suggestions.append(
                f"Strengthen {item['skill']} by adding a truthful "
                "project or experience example if available."
            )

    for issue in quality:
        suggestions.append(issue["advice"])

    result["suggestions"] = list(dict.fromkeys(suggestions))

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
