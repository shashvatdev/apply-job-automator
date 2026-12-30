"""setup.py: create your private job folder. Never overwrites a file you already have."""
import shutil
from common import HOME, TEMPLATES
import tracker

HOME.mkdir(parents=True, exist_ok=True)
for name in ("config.json", "facts.md", "resume.html"):
    target = HOME / name
    if target.exists():
        print("kept   ", target)
    else:
        shutil.copy(TEMPLATES / name, target)
        print("created", target)
(HOME / "Applications").mkdir(exist_ok=True)
todo = HOME / "TODO.md"
if not todo.exists():
    todo.write_text("# Waiting for you\n\n", encoding="utf-8")
tracker.load()
print("\nNext: fill in facts.md, config.json and resume.html, or run /job-apply setup and Claude will ask you.")
