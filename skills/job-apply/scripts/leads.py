"""leads.py: find open jobs that match config.json. One line per job; companies already in the tracker are left out.

  leads.py search                                   SmartRecruiters + Workable, by your keywords
  leads.py boards ashby:NAME lever:NAME greenhouse:NAME ...   specific company boards
"""
import collections, re, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from common import clean, config, fetch_json, min_years, same_company
import tracker

C = config()
words = lambda key: re.compile("|".join(C[key]) or r"(?!)", re.I)
WANT, AVOID, PLACE = words("title_include"), words("title_exclude"), words("locations")
STATS = collections.Counter()


def get(url):
    status, data = fetch_json(url)
    if data is None:
        STATS[f"failed ({status})"] += 1
    return data or {}


def ashby(b):
    for j in get(f"https://api.ashbyhq.com/posting-api/job-board/{b}").get("jobs", []):
        extra = " ".join(s.get("location", "") for s in j.get("secondaryLocations") or [])
        yield b, j["title"], f"{j.get('location', '')} {extra}", j["jobUrl"], j.get("descriptionPlain", "")


def lever(b):
    data = get(f"https://api.lever.co/v0/postings/{b}?mode=json")
    for j in data if isinstance(data, list) else []:
        cat = j.get("categories", {})
        text = j.get("descriptionPlain", "") + " ".join(clean(l["content"]) for l in j.get("lists", []))
        yield b, j["text"], " / ".join(cat.get("allLocations") or [cat.get("location") or ""]), j["hostedUrl"], text


def greenhouse(b):
    for j in get(f"https://boards-api.greenhouse.io/v1/boards/{b}/jobs?content=true").get("jobs", []):
        yield b, j["title"], j["location"]["name"], j["absolute_url"], clean(j.get("content"))


def workable(q):
    for j in get(f"https://jobs.workable.com/api/v1/jobs?query={quote(q)}&location={quote(C['country'])}").get("jobs", []):
        yield ((j.get("company") or {}).get("title", ""), j["title"], " / ".join(j.get("locations") or []) + ("" if C["country"] in str(j.get("locations")) else f" {C['country']}"),
               j["url"], clean(j.get("description")) + clean(j.get("requirementsSection")))


def smartrecruiters(q):
    for j in get(f"https://jobs.smartrecruiters.com/sr-jobs/search?keyword={quote(chr(34) + q + chr(34))}&limit=100").get("content", []):
        loc = j.get("location") or {}
        if (loc.get("country") or "").lower() != C["country_code"].lower() or not WANT.search(j["name"]) or AVOID.search(j["name"]):
            continue
        parts = (get(j["actions"]["details"]).get("jobAd") or {}).get("sections") or {}
        text = " ".join(clean((s or {}).get("text")) for s in parts.values() if isinstance(s, dict))
        yield j["company"]["name"], j["name"], f"{loc.get('city', '')} {C['country']}", j["applyUrl"].split("?")[0], text


BOARDS = {"ashby": ashby, "lever": lever, "greenhouse": greenhouse}


def run(tasks):
    known, seen, shown = [r[2] for r in tracker.rows()], set(), 0

    def one(task):
        try:
            return list(task[0](task[1]))
        except (KeyError, TypeError, AttributeError) as e:
            STATS[f"unreadable: {task[1]} ({e})"] += 1
            return []

    with ThreadPoolExecutor(8) as pool:
        for jobs in pool.map(one, tasks):
            for company, title, place, url, text in jobs:
                STATS["jobs read"] += 1
                years, key = min_years(text), (company.lower(), title.lower())
                if key in seen:
                    continue
                seen.add(key)
                if not PLACE.search(place):
                    STATS["other location"] += 1
                elif not WANT.search(title) or AVOID.search(title):
                    STATS["other title"] += 1
                elif years is not None and years > C["max_years"]:
                    STATS["too senior"] += 1
                elif any(same_company(company, k) for k in known):
                    STATS["already in tracker"] += 1
                else:
                    shown += 1
                    print(f"{company[:28]} | {title.strip()[:60]} | {place.strip()[:40]} | {'?' if years is None else years}y | {url}")
    print(f"{shown} leads | {dict(STATS)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["search"]:
        run([(f, q) for f in (smartrecruiters, workable) for q in C["keywords"]])
    elif a[:1] == ["boards"] and len(a) > 1 and all(x.partition(":")[0] in BOARDS and x.partition(":")[2] for x in a[1:]):
        run([(BOARDS[x.partition(":")[0]], x.partition(":")[2]) for x in dict.fromkeys(a[1:])])
    else:
        sys.exit(__doc__)
