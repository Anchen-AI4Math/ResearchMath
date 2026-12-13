"""Validate the work handoff without contacting GitHub."""
import json
from pathlib import Path
import unittest

class BoardTest(unittest.TestCase):
    def test_handoff(self):
        tasks = json.loads(Path("research/tasks.json").read_text(encoding="utf8"))
        ids = set()
        pending = set()
        for row in tasks:
            self.assertNotIn(row["id"], ids)
            self.assertTrue(set(row["depends"]) <= ids)
            ids.add(row["id"])
            for field in ("goal","branch","scope","input","accept","budget","status","evidence"):
                self.assertTrue(row[field])
            if row["status"] == "TODO":
                self.assertFalse(pending.intersection(row["scope"]))
                pending.update(row["scope"])
            if row["status"] in {"KERNEL", "MERGED"}:
                self.assertRegex(row["commit"], r"/commit/[0-9a-f]{40}$")
                self.assertRegex(row["pr"], r"/pull/[0-9]+$")
                self.assertTrue(row["run"])
            if row["status"] == "MERGED":
                self.assertRegex(row["merge_commit"], r"/commit/[0-9a-f]{40}$")
