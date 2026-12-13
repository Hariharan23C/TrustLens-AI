from .common import Report, clean_text
from . import textscan, url_check


def check(text, company_site=""):
    text = clean_text(text)
    r = Report("job")
    domains = textscan.scan(text, r, job=True)

    site = (company_site or "").strip()
    if site:
        try:
            flags, good, host = url_check.analyze(site.split()[0])
            for pts, t in flags:
                if pts:
                    r.flag(pts, f"Company website: {t}")
            for g in good:
                r.ok(f"Company website: {g}")
            reg = url_check.registered_domain(host)
            corp = [d for d in domains if d not in textscan.FREE_MAIL]
            if corp and all(url_check.registered_domain(d) != reg for d in corp):
                r.flag(15, "Email domain doesn't match the company website")
            elif corp:
                r.ok("Email domain matches the company website")
        except ValueError:
            r.flag(8, "Company website address is invalid")
    else:
        r.add_info("Add the company website to check that the recruiter's email matches it.")

    r.tip("Real companies never ask candidates to pay for a job, kit, ID card or training.")
    r.tip("Search the company on LinkedIn and check the recruiter's profile.")
    r.tip("Ask your placement cell about any off-campus offer before replying.")
    if not r.signals:
        r.ok("No common job-scam patterns found in the text")
    return r.to_dict()
