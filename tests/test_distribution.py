"""Offline checks for the published tree. Run with python -m unittest discover -s tests."""
import json
from pathlib import Path
import re
import statistics
import tempfile
import unittest
from unittest.mock import patch
import lab


class DistributionTest(unittest.TestCase):
    def test_build_and_upgrade(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(lab, "HOME", Path(temp)):
            programs = lab.build()
            for entry in ("app", "v3_store", "pro_api", "release", "hosted", "pro_tests"):
                self.assertIn(entry, programs)
            for path in programs.values():
                compile(path.read_bytes(), str(path), "exec")
            for name in ("bank/pro.js", "server/gui-lab-live/pages.json", "index.html", "start.cmd"):
                self.assertTrue((lab.HOME / name).exists(), name)
            for name in ("output/master/report.json", "models.json", ".env"):
                (lab.HOME / name).write_bytes(b"local data")
            lab.build()
            for name in ("output/master/report.json", "models.json", ".env"):
                self.assertEqual((lab.HOME / name).read_bytes(), b"local data")

    def test_published_metrics(self):
        data = json.loads((lab.ROOT / "docs/pro/cloud-comparison.json").read_text("utf-8-sig"))
        rows = data["rows"]
        self.assertEqual([m["id"] for m in data["models"]], ["deepseek-v4.1-flash-1017", "qwen3.5-flash"])
        self.assertEqual(len({r["id"] for r in rows}), 22)
        pages = {r["page"] for r in rows}
        self.assertEqual(len(pages), 5)
        self.assertEqual(sum(r["hits"][0] != r["hits"][1] for r in rows), 4)
        for i, (hits, score, ms, tokens) in enumerate([(19, .86, 3649, 4309), (21, .96, 4323, 6855)]):
            by_page = [[r for r in rows if r["page"] == page] for page in pages]
            self.assertEqual(sum(r["hits"][i] for r in rows), hits)
            self.assertAlmostEqual(statistics.mean(statistics.mean(r["hits"][i] for r in group)
                                                   for group in by_page), score)
            self.assertEqual(statistics.median(g[0]["pageMs"][i] for g in by_page), ms)
            self.assertEqual(sum(g[0]["tokens"][i] for g in by_page), tokens)

    def test_readme_links(self):
        for path in [lab.ROOT / "README.md", lab.ROOT / "docs/guide.md"]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text("utf-8-sig")):
                if not link.startswith(("https:", "http:", "#")):
                    self.assertTrue((path.parent / link.split("#")[0]).exists(), link)
