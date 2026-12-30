"""resume.py: build and check a tailored resume (HTML -> one-page PDF, printed by Chrome).

  resume.py new "Company" "Role"      copy your master resume.html into a job folder, ready to tailor
  resume.py build "<job folder>"      print the PDF and check it
"""
import datetime, html, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from pypdf import PdfReader
from common import HOME, clean, config

safe = lambda s: re.sub(r'[\\/:*?"<>|]+', " ", s).strip(" .")


def chrome():
    options = [os.environ.get("CHROME_PATH"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe",
               r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
               *map(shutil.which, ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"))]
    found = next((c for c in options if c and Path(c).exists()), None)
    return found or sys.exit("Chrome not found. Set CHROME_PATH to its full path.")


def new(company, role):
    folder = HOME / "Applications" / f"{datetime.date.today()} {safe(company)} - {safe(role)}"
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / "resume.html").exists():
        shutil.copy(HOME / "resume.html", folder / "resume.html")
    print(folder)


def build(folder):
    folder = Path(folder).expanduser().resolve()
    src, c = folder / "resume.html", config()
    company = folder.name[11:].split(" - ")[0]
    pdf = folder / (re.sub(r"\W+", "_", f"{c['name']} Resume {company}").strip("_") + ".pdf")
    pdf.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={tmp}",
                        "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()], capture_output=True, timeout=90)
    if not pdf.exists():
        sys.exit("NOT OK: Chrome did not make a PDF")
    pages = PdfReader(pdf).pages
    text = " ".join(" ".join(p.extract_text() for p in pages).split())
    problems = []
    if len(pages) != 1:
        problems.append(f"{len(pages)} pages, needs 1")
    problems += [f"missing from PDF: {k}" for k in ("name", "email") if c[k].lower() not in text.lower()]
    if re.search(r"YOUR_|\[[A-Z][A-Za-z ]+\]|lorem ipsum", text):
        problems.append("placeholder text left in")
    # A number that is neither in the master nor in facts.md may be invented.
    known = clean((HOME / "resume.html").read_text(encoding="utf-8")) + (HOME / "facts.md").read_text(encoding="utf-8")
    nums = lambda s: set(re.findall(r"\d[\d,.]*\d|\d", s))
    extra = sorted(nums(clean(src.read_text(encoding="utf-8"))) - nums(known))
    if extra:
        problems.append(f"numbers not in your master resume or facts.md: {extra}")
    print(f"NOT OK: {problems}" if problems else f"OK {pdf}")
    sys.exit(bool(problems))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "new":
        new(a[1], a[2])
    elif len(a) == 2 and a[0] == "build":
        build(a[1])
    else:
        sys.exit(__doc__)
