import re

from .common import FREE_MAIL, Report, clean_text
from . import textscan, url_check


def check(sender, subject, body):
    body = clean_text(f"{subject}\n{body}", 20000)
    sender = (sender or "").strip().lower()
    r = Report("email")

    if sender:
        m = re.search(r"@([\w.-]+)", sender)
        domain = m.group(1) if m else ""
        if domain:
            try:
                flags, _, _ = url_check.analyze(domain)
                pts = sum(p for p, _ in flags if p >= 18)
                if pts:
                    r.flag(min(pts, 30), f"Sender domain '{domain}' looks suspicious")
            except ValueError:
                r.flag(10, "Sender address looks malformed")
            claims = re.search(r"\b(hr|recruit\w*|careers?|support|bank|security team|official|billing)\b", sender + " " + body, re.I)
            if domain in FREE_MAIL and claims:
                r.flag(12, f"Sounds official but is sent from a free email ({domain})")
        else:
            r.flag(10, "Sender address looks malformed")
    else:
        r.add_info("No sender address given. Adding it makes the check stronger.")

    textscan.scan(body, r, job=False)
    r.tip("Hover over links to see the real address before clicking.")
    r.tip("Don't open attachments you weren't expecting.")
    if not r.signals:
        r.ok("No common phishing patterns found in the text")
    return r.to_dict()
