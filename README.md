# TrustLens AI

**Your Digital Safety Companion.** One dashboard, six checks, built for students.

Check whether any of these is true or fake:

- Website URL
- Email
- Job offer
- SMS / WhatsApp message
- PDF offer letter
- Image / poster

QR code check is planned for a future version.

## How it works

Each check runs a rule-based scoring engine (`checks/`). It looks for scam patterns such as
fee requests, OTP requests, look-alike domains, pressure words and risky links, then gives a
risk score from 0 to 100. Links are never opened, and pasted text is not stored.

## Run locally

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## Deploy on Render

1. Push this folder to GitHub.
2. Render -> New -> Web Service -> pick this repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Deploy. No API keys are needed.

## Project layout

```
app.py          Flask routes
database.py     anonymous check counter (SQLite)
checks/         the six check engines
templates/      index.html
static/         css and js
```
