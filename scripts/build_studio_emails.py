"""Build data/studio-emails.json: contact emails published on each studio's own website.

Used only server-side by api/lead.js to forward Book Now leads to the studio the lead is about.
Never guessed: an address is kept only when it appears in that studio's own scraped website text AND is
either on a free-mail domain or on the same domain as the studio's website. Junk/placeholder addresses
are dropped, and a studio with more than one qualifying address is skipped (ambiguous).
Output is NOT copied into dist/ (never published). Run: python3 scripts/build_studio_emails.py
"""
import json, re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
EM = re.compile(r"(?<![\w.+\-])[A-Za-z][\w.+\-]*@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")
FREE = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com", "aol.com", "verizon.net", "sbcglobal.net", "att.net", "live.com", "msn.com", "comcast.net", "elp.rr.com"}
JUNK_DOMAINS = {"example.com", "mailservice.com", "godaddy.com", "wix.com", "sentry.io", "squarespace.com", "domain.com", "email.com", "yourdomain.com"}
JUNK_LOCAL = {"filler", "mymail", "name", "yourname", "you", "user", "email", "example", "test"}
IMG = re.compile(r"\.(png|jpe?g|gif|webp|svg|css|js)$", re.I)


def host_root(url: str) -> str:
    h = (urlparse(url or "").hostname or "").lower()
    h = h[4:] if h.startswith("www.") else h
    return ".".join(h.split(".")[-2:]) if h else ""


def main() -> None:
    studios = json.loads((D / "studios.json").read_text())["studios"]
    enrich = json.loads((D / "website-enrichment.json").read_text())
    evid = json.loads((D / "website-evidence.json").read_text())
    out, skipped = {}, []
    for s in studios:
        pid = s["place_id"]
        text = json.dumps(enrich.get(pid, {})) + json.dumps(evid.get(pid, {}))
        site = host_root(s.get("website") or "")
        good = set()
        for e in {m.lower().rstrip(".") for m in EM.findall(text)}:
            local, dom = e.split("@", 1)
            if IMG.search(e) or dom in JUNK_DOMAINS or local in JUNK_LOCAL or re.match(r"^\d", local):
                continue
            if dom in FREE or (site and (dom == site or dom.endswith("." + site))):
                good.add(e)
        if len(good) == 1:
            out[f"{s['city_slug']}--{s['slug']}"] = good.pop()
        elif good:
            skipped.append((s["slug"], sorted(good)))
    (D / "studio-emails.json").write_text(json.dumps(dict(sorted(out.items())), indent=0) + "\n")
    print(len(out), "studios with an email;", len(skipped), "ambiguous skipped")
    for x in skipped:
        print("  skipped", x)


if __name__ == "__main__":
    main()
