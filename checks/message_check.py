from .common import Report, clean_text
from . import textscan


def check(text):
    text = clean_text(text, 5000)
    r = Report("message")
    textscan.scan(text, r, job=False)
    r.tip("Block and report the sender on WhatsApp or SMS if it is a scam.")
    r.tip("In India, report cyber fraud at cybercrime.gov.in or call 1930.")
    if not r.signals:
        r.ok("No common scam patterns found in the message")
    return r.to_dict()
