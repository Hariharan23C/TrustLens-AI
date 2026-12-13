"""Keyword and pattern rules shared by email, job, message, PDF and image checks."""
import re

from .common import EMAIL_RE, FREE_MAIL, URL_RE
from . import url_check

F = re.I | re.S

GENERAL = [
    (r"\b(urgent(ly)?|immediately|act now|within 24 hours|last chance|expires? (today|soon)|hurry|final notice)\b", 8,
     "Pressures you to act fast"),
    (r"\b(share|send|tell|give|forward|enter)\b.{0,30}\b(otp|pin|cvv|password|passcode)\b", 30,
     "Asks for an OTP, PIN or password"),
    (r"\b(you (have )?won|lottery|lucky draw|jackpot|prize money|congratulations.{0,40}(won|selected|winner))\b", 20,
     "Claims you won a prize"),
    (r"\b(kyc|account (will be |has been )?(blocked|suspended|closed|deactivated|frozen)|verify your account|"
     r"update your (bank|pan|aadhaar|account|details))\b", 22,
     "Threatens to block your account or asks for KYC/account updates"),
    (r"\b(guaranteed returns?|double your money|risk[- ]free|investment plan|crypto|bitcoin|trading tips)\b", 18,
     "Promises easy or guaranteed money"),
    (r"\bdear (customer|user|sir/madam|candidate|applicant|winner|account holder|friend)\b", 8,
     "Uses a generic greeting instead of your name"),
    (r"\b(gift card|google play card|amazon voucher|western union|moneygram)\b", 20,
     "Asks for gift cards or untraceable payment"),
    (r"\b(legal action|arrest warrant|police case|will be arrested|penalty)\b", 14,
     "Uses threats of legal action"),
    (r"\b(aadhaar|pan card|bank (account )?details|passport copy|credit card number|card number)\b.{0,40}"
     r"\b(send|share|submit|upload|reply)\b", 16,
     "Asks you to send sensitive ID or bank details"),
    (r"\.(exe|scr|apk|bat|vbs|js)\b", 22, "Mentions a risky file type (.exe, .apk, etc.)"),
    (r"\b(click (here|the link|below)|tap (here|the link))\b", 6, "Pushes you to click a link"),
    (r"\bforward (this )?(message|to)\b.{0,30}\b(friends|contacts|groups?|\d+)\b", 10,
     "Asks you to forward it to many people"),
]

JOB = [
    (r"\b(registration|processing|training|joining|security|refundable|laptop|kit|id card|interview|verification) "
     r"(fee|fees|deposit|charges?|amount)\b", 30, "Asks you to pay a fee or deposit for the job"),
    (r"\b(pay|deposit|transfer|send)\b.{0,40}(₹|rs\.?|inr|\$)\s?\d", 25, "Asks you to send money"),
    (r"\b(no|without) (an )?interview\b|selected without|direct(ly)? (selected|joining)", 22,
     "Offers a job with no interview"),
    (r"\bno experience (is )?(required|needed|necessary)\b", 10, "'No experience needed' for a well-paid job"),
    (r"(₹|rs\.?|inr|\$)\s?\d[\d,]*\s*(/|per|a)\s*(day|hour|daily|hr)", 18, "Promises unusually high daily or hourly pay"),
    (r"\b(earn|make)\b.{0,25}\b(daily|per day|from home|weekly)\b", 14, "Promises easy earnings from home"),
    (r"\b(work from home|data entry|typing job|like (and )?subscribe|review products|part[- ]time)\b.{0,80}"
     r"\b(earn|income|salary|pay)\b", 10, "Typical pattern of task or work-from-home scam jobs"),
    (r"\b(telegram|whatsapp)\b.{0,50}\b(contact|apply|join|message|chat|hr)\b", 14,
     "Moves the hiring process to Telegram or WhatsApp"),
    (r"\b(limited (seats|vacancies|slots)|only \d+ (seats|vacancies|slots)|hurry up)\b", 8,
     "Creates fake scarcity"),
    (r"\b(offer letter|appointment letter|joining letter)\b.{0,60}\b(after|on) (payment|paying|deposit)", 25,
     "Offer letter is tied to a payment"),
]


def _run(text, rules, report):
    for pattern, pts, label in rules:
        if re.search(pattern, text, F):
            report.flag(pts, label)


def _style(text, report):
    letters = [c for c in text if c.isalpha()]
    if len(letters) > 40 and sum(c.isupper() for c in letters) / len(letters) > 0.5:
        report.flag(6, "Written mostly in capital letters")
    if text.count("!") >= 4:
        report.flag(6, "Uses lots of exclamation marks")


def _links(text, report):
    seen = set()
    for raw in URL_RE.findall(text)[:8]:
        raw = raw.rstrip(".,);]")
        try:
            flags, _, host = url_check.analyze(raw)
        except ValueError:
            continue
        if host in seen:
            continue
        seen.add(host)
        total = sum(p for p, _ in flags)
        if total >= 25:
            top = max(flags, key=lambda f: f[0])[1] if flags else "risky"
            report.flag(min(total, 30), f"Contains a risky link ({host}): {top.lower()}")
    if URL_RE.search(text) and not seen:
        pass


def _emails(text, report, job=False):
    domains = {m.lower() for m in EMAIL_RE.findall(text)}
    free = sorted(d for d in domains if d in FREE_MAIL)
    if free and job:
        report.flag(15, f"Recruiter contact uses a free email ({free[0]}), not a company domain")
    return domains


def scan(text, report, job=False, general=True):
    if general:
        _run(text, GENERAL, report)
    if job:
        _run(text, JOB, report)
    _style(text, report)
    _links(text, report)
    return _emails(text, report, job=job)
