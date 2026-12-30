"""Shared helpers. Your private data lives in JOB_HOME (default ~/job-search), never in this repo."""
import html, json, os, re, sys, urllib.error, urllib.request
from pathlib import Path

HOME = Path(os.environ.get("JOB_HOME", "~/job-search")).expanduser()
TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
SUFFIX = r"\b(inc|llc|ltd|limited|pvt|private|pty|corp|corporation|co|company|gmbh|technologies|technology|tech|solutions|software|labs|group|global|hq|io)\b"


def config():
    path = HOME / "config.json"
    if not path.exists():
        sys.exit(f"No {path}. Run: python3 setup.py")
    return json.loads(path.read_text(encoding="utf-8"))


def company_key(name):
    """'Acme AI Inc.' and 'ACME AI' are the same company."""
    s = re.sub(r"\(.*?\)", " ", str(name or "").lower())
    plain = re.sub(r"[\W_]+", " ", s)
    return re.sub(r"\s", "", re.sub(SUFFIX, " ", plain)) or re.sub(r"\s", "", plain)


def same_company(a, b):
    a, b = company_key(a), company_key(b)
    return bool(a) and (a == b or (min(len(a), len(b)) > 5 and (a.startswith(b) or b.startswith(a))))


def fetch(url):
    """Return (status, text). Status 0 means the request itself failed."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; apply-job-automator)"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt:
                return e.code, ""
        except Exception:
            if attempt:
                return 0, ""


def fetch_json(url):
    status, text = fetch(url)
    try:
        return status, json.loads(text) if status == 200 else None
    except ValueError:
        return status, None


def clean(s):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", html.unescape(s or ""), flags=re.S | re.I)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def min_years(text):
    """Lowest 'N years' figure in a posting, or None."""
    found = re.findall(r"(\d{1,2})\s*(?:\+|-|–|to|or more)?\s*(?:\d{1,2})?\s*\+?\s*(?:years|yrs)", text, re.I)
    nums = [int(n) for n in found if int(n) < 16]
    return min(nums) if nums else None


def requirements(text, n=1500):
    m = re.search(r"(what (we.re|you.ll) (look|bring|need)|requirements|qualifications|who you are|must.have|about you|looking for)", text, re.I)
    start = m.start() if m else 0
    return text[start:start + n]
