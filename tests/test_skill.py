import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest.mock import patch

from skills_ref import validate
from maintenance import catalog, report

ROOT = Path("skills/yt-dlp")


class Skill(unittest.TestCase):
    def test_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            installed = shutil.copytree(ROOT, Path(tmp) / "yt-dlp")
            self.assertFalse(validate(installed))
            doc = (installed / "SKILL.md").read_text(encoding="utf-8")
            self.assertLess(len(doc.splitlines()), 500)
            for path in installed.rglob("*"):
                self.assertFalse(path.is_symlink())
                if path.is_file() and path.name != "SKILL.md":
                    self.assertIn(path.relative_to(installed).as_posix(), doc)
            for link in re.findall(r'\]\(([^)]+)\)', doc):
                self.assertTrue((installed / link).is_file(), link)

    def test_text(self):
        for name in subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0"):
            if not name:
                continue
            path = Path(name)
            self.assertFalse(path.is_symlink())
            text = path.read_text(encoding="utf-8")
            self.assertFalse(any(unicodedata.category(c).startswith("C") and c not in "\n\t" for c in text), name)
            self.assertNotRegex(text, r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{35,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----")
            if path.suffix == ".py":
                compile(text, name, "exec")

    def test_links(self):
        cmd = [sys.executable, str(ROOT / "scripts/links.py")]
        text = "(https://example.org/a) https://example.org/a file:///a https://u:p@host/a https://[bad"
        self.assertEqual(json.loads(subprocess.check_output(cmd, text=True, input=text)), ["https://example.org/..."])

    def test_reference(self):
        output = subprocess.check_output(["yt-dlp", "--ignore-config", "--no-plugin-dirs", "--help"], text=True)
        reference = catalog.index(catalog.CATALOG.read_text(encoding="utf-8"))
        self.assertGreater(len(reference), 200)
        self.assertEqual(reference.keys(), catalog.index(output).keys())

    def test_changes(self):
        result = catalog.compare("    --old\n    --keep a", "    --new\n    --keep b")
        for value in ["Added (1): --new", "Removed (1): --old", "defaults (1): --keep"]:
            self.assertIn(value, result)

    @patch.object(report, "api")
    def test_issues(self, api):
        api.return_value = []
        report.report("upstream-update", "Added (1): --new")
        endpoint, data = api.call_args.args
        self.assertEqual(endpoint, "")
        self.assertIn("feature-gap", data["labels"])
        issue = dict(data, user={"login": "github-actions[bot]"}, number=4, labels=[])
        api.return_value = [issue]
        api.reset_mock()
        report.report("upstream-update", data["body"])
        self.assertEqual(api.call_count, 1)
        report.report("upstream-update", "Changed")
        self.assertEqual(api.call_args.args[0], "/4")
        issue["user"]["login"] = "stranger"
        report.report("upstream-update", "Changed")
        self.assertEqual(api.call_args.args[0], "")
