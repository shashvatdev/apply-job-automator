"""jd.py URL ...: only the requirements part of each job page, to save tokens."""
import re, sys
from common import clean, fetch, fetch_json, min_years, requirements


def read(url):
    m = re.search(r"jobs\.ashbyhq\.com/([^/]+)/([0-9a-f-]{36})", url)
    if m:
        _, d = fetch_json(f"https://api.ashbyhq.com/posting-api/job-board/{m[1]}")
        return next((j["descriptionPlain"] for j in (d or {}).get("jobs", []) if j["id"] == m[2]), "")
    m = re.search(r"jobs\.lever\.co/([^/]+)/([0-9a-f-]{36})", url)
    if m:
        _, j = fetch_json(f"https://api.lever.co/v0/postings/{m[1]}/{m[2]}?mode=json")
        return (j["descriptionPlain"] + " " + " ".join(l["text"] + ": " + clean(l["content"]) for l in j["lists"])) if j else ""
    return clean(fetch(url)[1])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for u in sys.argv[1:]:
        text = " ".join(read(u).split())
        if len(text) < 200:
            print(f"== {u}\nCLOSED, or needs a browser to read")
        else:
            print(f"== {u}\nyears: {min_years(text)}\n{requirements(text)}")
