"""Static website URL analysis. TrustLens never opens the link, so it is safe."""
import re
from urllib.parse import urlparse

from .common import Report, clean_text

BAD_TLDS = {
    "xyz", "top", "tk", "ml", "ga", "cf", "gq", "click", "work", "loan",
    "icu", "buzz", "rest", "monster", "cyou", "sbs", "support", "zip", "mov",
}
SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy",
    "shorturl.at", "ow.ly", "tiny.cc", "rebrand.ly", "wa.me",
}
BRANDS = [
    "paypal", "google", "amazon", "microsoft", "apple", "facebook", "instagram",
    "whatsapp", "netflix", "sbi", "hdfc", "icici", "paytm", "phonepe", "flipkart",
    "linkedin", "naukri", "indeed", "gpay", "airtel", "jio", "irctc", "uidai",
]
TRUSTED = {
    "google.com", "youtube.com", "github.com", "microsoft.com", "apple.com",
    "amazon.com", "amazon.in", "wikipedia.org", "linkedin.com", "naukri.com",
    "indeed.com", "flipkart.com", "paytm.com", "sbi.co.in", "hdfcbank.com",
    "icicibank.com", "whatsapp.com", "facebook.com", "instagram.com",
    "x.com", "twitter.com", "netflix.com", "paypal.com", "gov.in", "nic.in",
    "irctc.co.in", "uidai.gov.in", "anthropic.com", "python.org",
}
RISKY_WORDS = re.compile(
    r"(login|signin|verify|update|secure|account|bank|free|gift|prize|otp|"
    r"kyc|claim|reward|wallet|recover|suspend|unlock)", re.I
)
IP_RE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def registered_domain(host):
    parts = host.split(".")
    if len(parts) >= 3 and parts[-2] in {"co", "com", "org", "net", "gov", "ac", "edu"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def normalise(raw):
    raw = raw.strip().strip("<>\"'")
    explicit_http = raw.lower().startswith("http://")
    if not re.match(r"^[a-z][a-z0-9+.-]*://", raw, re.I):
        raw = "https://" + raw
    return raw, explicit_http


def analyze(raw):
    """Return (list of (points, text), list of good strings, host)."""
    url, explicit_http = normalise(raw)
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if not host or "." not in host and not IP_RE.match(host):
        raise ValueError("That doesn't look like a valid website address.")

    flags, good = [], []
    reg = registered_domain(host)
    name = reg.split(".")[0]
    tld = host.split(".")[-1]

    if explicit_http:
        flags.append((15, "Uses plain http, so the connection is not encrypted"))
    elif parsed.scheme == "https":
        good.append("Uses https")
    if IP_RE.match(host):
        flags.append((30, "Uses a raw IP address instead of a domain name"))
    if "@" in url.split("//", 1)[-1].split("/", 1)[0]:
        flags.append((25, "Contains '@' in the address, a trick to hide the real site"))
    if host in SHORTENERS:
        flags.append((15, "Link shortener hides the real destination"))
    if tld in BAD_TLDS:
        flags.append((18, f"Uses a risky domain ending (.{tld}) common in scams"))
    if "xn--" in host:
        flags.append((25, "Uses look-alike (punycode) characters in the domain"))
    if host.count(".") >= 4:
        flags.append((12, "Has too many subdomains"))
    if host.count("-") >= 3:
        flags.append((10, "Has many hyphens in the domain"))
    if sum(c.isdigit() for c in host) >= 4 and not IP_RE.match(host):
        flags.append((8, "Domain contains many digits"))
    if len(url) > 90:
        flags.append((8, "Very long address"))

    tokens = set(re.split(r"[.\-]", host))
    for brand in BRANDS:
        if brand in tokens and name != brand:
            flags.append((30, f"Uses the name '{brand}' but is not the real {brand} site"))
            break
    else:
        fixed = name.replace("1", "l").replace("0", "o").replace("rn", "m")
        for brand in BRANDS:
            if fixed == brand and name != brand:
                flags.append((35, f"Looks like '{brand}' with swapped characters"))
                break

    path = (parsed.path or "") + "?" + (parsed.query or "")
    hits = {m.lower() for m in RISKY_WORDS.findall(host + path)}
    if hits:
        flags.append((min(15, 5 * len(hits)), "Contains pressure words: " + ", ".join(sorted(hits)[:4])))

    if reg in TRUSTED and not any(p >= 25 for p, _ in flags):
        good.append(f"{reg} is a well-known domain")
        flags = [(max(0, p - 10), t) for p, t in flags]
    return flags, good, host


def check(raw):
    raw = clean_text(raw, 2000)
    flags, good, host = analyze(raw.split()[0])
    r = Report("url")
    for pts, text in flags:
        if pts:
            r.flag(pts, text)
    for g in good:
        r.ok(g)
    r.add_info(f"Checked the address only: {host}. The page itself was never opened.")
    r.tip("If it claims to be a bank or app, type the official address yourself instead of using this link.")
    r.note = (
        "A clean result doesn't guarantee a site is safe, since brand-new scam sites can look normal. "
        "Look for the padlock, spelling mistakes and unusual requests."
    )
    return r.to_dict()
