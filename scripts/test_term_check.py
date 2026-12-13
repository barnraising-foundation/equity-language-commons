#!/usr/bin/env python3
"""Tests for lint F8 (a guidance quote must name the page's term or an alias).

Run: python3 scripts/test_term_check.py
"""

import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import off_term_entries, passage_mentions, term_variants, yaml_dq  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def page(term, slug, entries, aliases=()):
    """A minimal term page. entries: (org, quote, override-or-None)."""
    lines = ["---", f'term: "{term}"', f'slug: "{slug}"']
    if aliases:
        lines.append("aliases:")
        lines += [f'  - "{a}"' for a in aliases]
    lines.append("guidance:")
    for org, quote, override in entries:
        lines += [f'  - org: "{org}"', f'    quote: "{quote}"', '    quote_loc: "p. 1"']
        if override is not None:
            lines.append(f'    term_check_override: "{override}"')
        lines.append('    confidence: "VERIFIED"')
    lines += ["---", "", "## Synthesis", ""]
    return "\n".join(lines)


class Matching(unittest.TestCase):
    def test_other_term_is_not_a_mention(self):
        v = term_variants("Latinx", "latinx", ["LatinX"])
        self.assertFalse(passage_mentions("defaults to 'Latino,' not 'Hispanic'", v))
        self.assertTrue(passage_mentions("use 'Latinx' if someone self-identifies", v))

    def test_whole_words_only(self):
        v = term_variants("Latine", "latine", ["Latin@"])
        self.assertFalse(passage_mentions("people of Latin American heritage", v))
        self.assertTrue(passage_mentions("Latin@ and Latine", v))
        self.assertFalse(passage_mentions("the tribalism trap", term_variants("Tribe", "tribe", [])))
        self.assertFalse(passage_mentions("transgender people", term_variants("Gender", "gender", [])))

    def test_hyphens_case_accents_plurals(self):
        self.assertTrue(passage_mentions("Two-Spirit people", term_variants("Two Spirit", "two-spirit", [])))
        self.assertTrue(passage_mentions("Diné and LATINXS", term_variants("Latinx", "latinx", [])))
        self.assertTrue(passage_mentions("persons with a disability",
                                         term_variants("X", "x", ["person with a disability"])))

    def test_slash_titles_count_each_part(self):
        v = term_variants("Latino / Latina", "latino", [])
        self.assertTrue(passage_mentions("Latina, if we know", v))

    def test_yaml_escapes_decoded(self):
        v = term_variants("People With Disabilities", "people-with-disabilities", [])
        self.assertTrue(passage_mentions(yaml_dq(r"disabled\nCorrect:\npeople with disabilities"), v))
        self.assertTrue(passage_mentions(yaml_dq(r"Use Latin\u0078."), term_variants("Latinx", "latinx", [])))

    def test_accents_fold(self):
        self.assertTrue(passage_mentions("the Diné Nation", {"dine"}))

    def test_y_to_ies_plural(self):
        self.assertTrue(passage_mentions("disabilities", {"disability"}))
        self.assertTrue(passage_mentions("allies", {"ally"}))
        self.assertFalse(passage_mentions("alloys", {"ally"}))


class Entries(unittest.TestCase):
    def test_flags_only_the_off_term_entry(self):
        text = page("Latinx", "latinx", [
            ("Good Org", "Use Latinx when someone self-identifies.", None),
            ("Off Org", "Use Latino, not Hispanic.", None),
        ])
        self.assertEqual([o for o, _, _ in off_term_entries(text, "latinx")], ["Off Org"])

    def test_alias_counts(self):
        text = page("Latinx", "latinx", [("A", "Latine is newer.", None)], aliases=["Latine"])
        self.assertEqual(off_term_entries(text, "latinx"), [])

    def test_inline_aliases_count(self):
        text = page("Latinx", "latinx", [("A", "Latine is newer.", None)])
        text = text.replace('slug: "latinx"', 'slug: "latinx"\naliases: ["Latine", "Latin@"]')
        self.assertEqual(off_term_entries(text, "latinx"), [])

    def test_unreadable_quote_format_is_reported(self):
        text = page("Latinx", "latinx", [("A", "x", None)]).replace('quote: "x"', "quote: 'Use Latino.'")
        self.assertIn("can't read", off_term_entries(text, "latinx")[0][1])

    def test_comment_after_override_does_not_count(self):
        text = page("Ally", "ally", [("A", "An action.", "ok")])
        text = text.replace('override: "ok"', 'override: "ok"  # "fifteen extra characters"')
        self.assertEqual(off_term_entries(text, "ally")[0][1], "override reason too short")

    def test_override_needs_a_real_reason(self):
        ok = page("Ally", "ally", [("A", "An action, not an identity.",
                                    "Sits under the source's own Ally entry.")])
        self.assertEqual(off_term_entries(ok, "ally"), [])
        short = page("Ally", "ally", [("A", "An action, not an identity.", "ok")])
        self.assertEqual(off_term_entries(short, "ally")[0][1], "override reason too short")

    def test_null_quote_is_skipped(self):
        text = page("Ally", "ally", []).replace("guidance:", 'guidance:\n  - org: "A"\n    quote: null')
        self.assertEqual(off_term_entries(text, "ally"), [])

    def test_catches_the_three_original_latinx_misfilings(self):
        """The Latinx page before 87c3fc0 carried Sierra Club, SEIU and Casey
        entries about Hispanic/Latino. The check must flag exactly those."""
        old = subprocess.run(
            ["git", "-C", ROOT, "show", "87c3fc0^:site/src/content/terms/latinx.md"],
            capture_output=True, text=True)
        if old.returncode != 0:
            self.skipTest("git history for 87c3fc0 not available")
        orgs = sorted(o for o, _, _ in off_term_entries(old.stdout, "latinx"))
        # DSG's own Latinx entry opens with the pronunciation, so it also
        # flags there; today's page carries an override for it.
        self.assertEqual(orgs, ["Annie E. Casey Foundation", "Diversity Style Guide",
                                "SEIU", "Sierra Club"])


if __name__ == "__main__":
    unittest.main()
