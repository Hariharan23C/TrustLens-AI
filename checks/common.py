"""Shared result object used by every check."""
import re

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"')]+", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")

FREE_MAIL = {
    "gmail.com", "yahoo.com", "yahoo.in", "outlook.com", "hotmail.com",
    "rediffmail.com", "proton.me", "protonmail.com", "aol.com", "mail.com",
    "yandex.com", "icloud.com", "live.com", "zoho.in",
}

GENERAL_TIPS = [
    "Never share OTPs, PINs, passwords or card details with anyone.",
    "Do not pay money to get a job, a prize or a refund.",
    "Confirm on the company's official website or phone number, not the one in the message.",
]


class Report:
    def __init__(self, kind):
        self.kind = kind
        self.points = 0
        self.signals = []
        self.good = []
        self.info = []
        self.tips = []
        self.note = None
        self.unknown = False

    def flag(self, pts, text):
        sev = "high" if pts >= 20 else "medium" if pts >= 10 else "low"
        self.points += pts
        self.signals.append({"text": text, "severity": sev})

    def ok(self, text):
        self.good.append(text)

    def add_info(self, text):
        self.info.append(text)

    def tip(self, text):
        if text not in self.tips:
            self.tips.append(text)

    def to_dict(self):
        risk = min(100, self.points)
        if self.unknown:
            level, label = "unknown", "Not enough to judge"
        elif risk < 20:
            level, label = "safe", "Looks safe"
        elif risk < 45:
            level, label = "warn", "Suspicious"
        else:
            level, label = "danger", "Likely fake"
        tips = list(self.tips)
        if level in ("warn", "danger"):
            for t in GENERAL_TIPS:
                if t not in tips:
                    tips.append(t)
        self.signals.sort(key=lambda s: {"high": 0, "medium": 1, "low": 2}[s["severity"]])
        return {
            "kind": self.kind,
            "risk": risk,
            "level": level,
            "verdict": label,
            "signals": self.signals,
            "good": self.good,
            "info": self.info,
            "tips": tips,
            "note": self.note
            or "This is an automated screening, not proof. When unsure, verify directly with the company.",
        }


def clean_text(text, limit=20000):
    text = (text or "").strip()
    if not text:
        raise ValueError("Please enter something to check.")
    return text[:limit]
