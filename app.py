import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from flask import Flask, jsonify, render_template, request

import database
from checks import email_check, image_check, job_check, message_check, pdf_check, url_check

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB uploads
database.init_db()

TEXT_CHECKS = {
    "url": lambda f: url_check.check(f.get("url", "")),
    "email": lambda f: email_check.check(f.get("sender", ""), f.get("subject", ""), f.get("body", "")),
    "job": lambda f: job_check.check(f.get("text", ""), f.get("company_site", "")),
    "message": lambda f: message_check.check(f.get("text", "")),
}


def _file(name):
    f = request.files.get(name)
    if not f or not f.filename:
        raise ValueError("Please choose a file to upload.")
    return f


FILE_CHECKS = {
    "pdf": lambda f: pdf_check.check(_file("file")),
    "image": lambda f: image_check.check(_file("file"), f.get("text", "")),
}


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/stats")
def stats():
    return jsonify(database.get_stats())


@app.post("/api/check/<kind>")
def run_check(kind):
    handler = TEXT_CHECKS.get(kind) or FILE_CHECKS.get(kind)
    if not handler:
        return jsonify(error="Unknown check type."), 404
    try:
        result = handler(request.form)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("check failed")
        return jsonify(error="Something went wrong while checking. Please try again."), 500
    database.save_check(kind, result["level"], result["risk"])
    return jsonify(result)


@app.errorhandler(413)
def too_big(_):
    return jsonify(error="File is too large. The limit is 5 MB."), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("FLASK_DEBUG") == "1")
