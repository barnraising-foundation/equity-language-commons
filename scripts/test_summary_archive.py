#!/usr/bin/env python3
"""Tests for verify-content's summary-archive refusal (V1 SUMMARY-ONLY).

Run: python3 scripts/test_summary_archive.py
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SUMMARY_LIST, is_summary_archive, listed_summaries  # noqa: E402


class SummaryArchives(unittest.TestCase):
    def write(self, name, text):
        path = os.path.join(self.dir.name, name)
        with open(path, "w") as f:
            f.write(text)
        return path

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.dir.cleanup()

    def test_marker_in_header_flags_file(self):
        p = self.write("a.md", "<!--\narchive_kind: summary\nNOT SOURCE TEXT\n-->\n# Notes\n")
        self.assertTrue(is_summary_archive(p, set()))

    def test_listed_basename_flags_file(self):
        p = self.write("notes.md", "# Overview\nRarely use words like victim.\n")
        self.assertTrue(is_summary_archive(p, {"notes.md"}))

    def test_real_text_passes(self):
        p = self.write("guide.md", "<!-- extracted_from: guide.pdf -->\nWords like victim should be used rarely.\n")
        self.assertFalse(is_summary_archive(p, {"notes.md"}))

    def test_marker_deep_in_body_does_not_count(self):
        # A source that happens to discuss 'archive_kind' far below the header
        # is still source text; only the header marks a summary.
        p = self.write("long.md", "x\n" * 400 + "archive_kind: summary\n")
        self.assertFalse(is_summary_archive(p, set()))

    def test_list_file_parses(self):
        p = self.write("list.txt", "# comment\nfoo.md | why\n\nbar.md|why\n")
        from pathlib import Path
        self.assertEqual(listed_summaries(Path(p)), {"foo.md", "bar.md"})

    def test_repo_list_names_the_known_summaries(self):
        names = listed_summaries(SUMMARY_LIST)
        self.assertIn("wfpusa-writing-with-dignity-2022-research-summary.md", names)
        self.assertIn("radicalcopyeditor-trans-style-guide-2017-research-summary.md", names)
        self.assertNotIn("radicalcopyeditor-trans-style-guide-2017.md", names)
        self.assertNotIn("wfpusa-writing-with-dignity-2022.md", names)


if __name__ == "__main__":
    unittest.main()
