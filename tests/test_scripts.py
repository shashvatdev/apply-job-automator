"""Run: python3 -m unittest discover tests   (no network needed; the PDF test needs Chrome)"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills/job-apply/scripts"


class Scripts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "jobs"
        self.run_script("setup.py")
        cfg = json.loads((self.home / "config.json").read_text())
        cfg.update(name="Asha Rao", email="asha@example.com")
        (self.home / "config.json").write_text(json.dumps(cfg))

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, name, *args):
        r = subprocess.run([sys.executable, SCRIPTS / name, *args], capture_output=True, text=True,
                           env={**os.environ, "JOB_HOME": str(self.home)})
        return r.returncode, r.stdout + r.stderr

    def add(self, kind, company, link, *more):
        return self.run_script("tracker.py", "add", kind, company, "Engineer", "Pune", link, "note", *more)

    def test_setup_keeps_existing_files(self):
        (self.home / "facts.md").write_text("mine")
        self.run_script("setup.py")
        self.assertEqual((self.home / "facts.md").read_text(), "mine")

    def test_duplicates_are_stopped(self):
        self.assertEqual(self.add("sent", "Acme AI Inc.", "https://x/1")[0], 0)
        code, out = self.add("sent", "ACME AI", "https://x/2")
        self.assertNotEqual(code, 0)
        self.assertIn("STOP", out)
        self.assertEqual(self.add("sent", "ACME AI", "https://x/2", "--again")[0], 0)
        self.assertNotEqual(self.add("sent", "Acme AI", "https://x/1", "--again")[0], 0)

    def test_ids_update_and_count(self):
        self.add("skip", "One", "https://x/1")
        self.assertIn("A0002", self.add("need", "Two", "https://x/2")[1])
        self.assertEqual(self.run_script("tracker.py", "update", "A0002", "Sent", "done")[0], 0)
        self.assertIn("'Sent': 1", self.run_script("tracker.py", "count")[1])
        self.assertNotEqual(self.run_script("tracker.py", "update", "A9999", "Sent")[0], 0)

    def test_min_years(self):
        sys.path.insert(0, str(SCRIPTS))
        from common import min_years, same_company
        self.assertEqual(min_years("2-4 years of experience, 5+ years preferred"), 2)
        self.assertIsNone(min_years("no number here"))
        self.assertFalse(same_company("Meta", "Metabase"))

    def test_resume_build_and_invented_number(self):
        page = "<h1>Asha Rao</h1><p>asha@example.com</p><p>Cut load time by 40%</p>"
        (self.home / "resume.html").write_text(page)
        _, out = self.run_script("resume.py", "new", "Acme", "Engineer")
        folder = Path(out.strip().splitlines()[-1])
        code, out = self.run_script("resume.py", "build", str(folder))
        if "Chrome not found" in out:
            self.skipTest("no Chrome")
        self.assertEqual(code, 0, out)
        (folder / "resume.html").write_text(page.replace("40", "95"))
        code, out = self.run_script("resume.py", "build", str(folder))
        self.assertNotEqual(code, 0)
        self.assertIn("95", out)


if __name__ == "__main__":
    unittest.main()
