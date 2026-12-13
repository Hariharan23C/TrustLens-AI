import io
import re

from pypdf import PdfReader

from .common import Report
from . import textscan


def check(file_storage):
    data = file_storage.read()
    if not data.startswith(b"%PDF"):
        raise ValueError("That file isn't a valid PDF.")
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            reader.decrypt("")
        pages = reader.pages[:10]
        text = "\n".join((p.extract_text() or "") for p in pages).strip()
        meta = reader.metadata
    except Exception:
        raise ValueError("Couldn't read this PDF. It may be damaged or password protected.")

    r = Report("pdf")
    r.add_info(f"Read {len(pages)} page(s) of the PDF.")

    if meta:
        producer = f"{meta.get('/Producer', '')} {meta.get('/Creator', '')}".strip()
        if producer:
            r.add_info(f"Created with: {producer[:80]}")

    if len(text) < 80:
        r.unknown = True
        r.note = ("This PDF has little or no selectable text, so it may be a scan. "
                  "Upload it as an image instead, or paste the text into the Job offer check.")
        return r.to_dict()

    textscan.scan(text, r, job=True)

    sections = {
        "a date": r"\b(date|dated)\b|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\b\d{1,2}(st|nd|rd|th)? (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)",
        "a job title": r"\b(designation|position|role|job title|intern(ship)?)\b",
        "pay details": r"\b(ctc|salary|stipend|compensation|remuneration)\b",
        "a signature or HR name": r"\b(sincerely|regards|signature|authori[sz]ed|signatory|human resources|\bhr\b)\b",
    }
    missing = [k for k, p in sections.items() if not re.search(p, text, re.I)]
    if len(missing) >= 2:
        r.flag(10, "Missing things a real letter usually has: " + ", ".join(missing))
    else:
        r.ok("Has the usual parts of an offer letter (date, role, pay, signature)")

    r.tip("Real offer letters come from a company email address and have verifiable contact details.")
    r.tip("Call the company's official HR number (from their website) to confirm the offer.")
    if not r.signals:
        r.ok("No common fake-offer patterns found in the text")
    return r.to_dict()
