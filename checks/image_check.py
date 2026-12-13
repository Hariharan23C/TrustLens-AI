import io

from PIL import Image

from .common import Report
from . import textscan


def _ocr(img):
    try:
        import pytesseract  # optional, needs the tesseract binary
        return pytesseract.image_to_string(img)
    except Exception:
        return ""


def check(file_storage, pasted_text=""):
    data = file_storage.read()
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except Exception:
        raise ValueError("That doesn't look like a valid image.")

    r = Report("image")
    w, h = img.size
    r.add_info(f"Image size: {w}x{h}px")

    if min(w, h) < 400:
        r.flag(6, "Very low resolution, often a re-shared or edited screenshot")
    try:
        software = str(img.getexif().get(305, "")).strip()
    except Exception:
        software = ""
    if software:
        r.add_info(f"Edited or exported with: {software[:60]}")
        if any(s in software.lower() for s in ("photoshop", "gimp", "picsart", "snapseed")):
            r.flag(8, "Image metadata shows it was edited in a photo editor")

    text = ((pasted_text or "") + "\n" + _ocr(img)).strip()
    if len(text) < 20:
        r.unknown = True
        r.note = ("TrustLens can't read the words inside this image on this server. "
                  "Type or paste the text from the poster in the box, then check again.")
        return r.to_dict()

    textscan.scan(text, r, job=True)
    r.tip("Search the company name plus 'scam' or 'fake' before you apply.")
    r.tip("Check that the poster's contact email and website match the company's official site.")
    if not r.signals:
        r.ok("No common scam patterns found in the poster text")
    return r.to_dict()
