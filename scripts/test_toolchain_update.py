"""Offline tests of stable-release selection; no API or Lean installation needed."""
import unittest
from update_toolchain import candidates, version


def release(tag, pre=False, draft=False):
    return {"tag_name": tag, "prerelease": pre, "draft": draft}


class TestSelection(unittest.TestCase):
    def test_numeric_order(self):
        rows = [release("v4.9.0"), release("v4.10.0"), release("v4.10.1")]
        self.assertEqual(candidates(rows, rows, "v4.8.0"),
                         ["v4.10.1", "v4.10.0", "v4.9.0"])

    def test_excludes_prerelease_draft_and_nightly(self):
        rows = [release("v4.37.0-rc2"), release("nightly-2026-12-10"),
                release("v4.38.0", pre=True), release("v4.39.0", draft=True),
                release("v4.36.1")]
        self.assertEqual(candidates(rows, rows, "v4.36.0"), ["v4.36.1"])

    def test_requires_both_releases(self):
        lean = [release("v4.38.0"), release("v4.37.0")]
        mathlib = [release("v4.37.0"), release("v4.36.0")]
        self.assertEqual(candidates(lean, mathlib, "v4.36.0"), ["v4.37.0"])

    def test_never_downgrades_or_repeats(self):
        rows = [release("v4.35.0"), release("v4.36.0")]
        self.assertEqual(candidates(rows, rows, "v4.36.0"), [])

    def test_rejects_nonstable_current(self):
        with self.assertRaises(ValueError):
            version("v4.36.0-rc1")


if __name__ == "__main__":
    unittest.main()
