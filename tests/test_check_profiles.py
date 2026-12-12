"""Tests for scripts/check-profiles.py, observed through its output and exit status.

Each test builds a small tree in a temporary directory: a roster that seats
two lenses, their records, a profile for each, and a members index. The
last test runs the check on this repository itself.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(REPO, "scripts", "check-profiles.py")

LENSES = {
    "alpha-heat": ("Alpha heat lens", "core"),
    "beta-spice": ("Beta spice lens", "specialist"),
}

ROSTER = (
    "# The council\n\n"
    "## Core lenses\n\n"
    "### [Alpha heat lens](vetting/alpha-heat.md)\n\n"
    "- **Job:** Heat\n\n"
    "## On-demand specialists\n\n"
    "### [Beta spice lens](vetting/beta-spice.md)\n\n"
    "- **Job:** Spice\n"
)

INDEX_HEAD = (
    "# Council members\n\n"
    "| Member | Seat | What it is for | When to seat it |\n"
    "| --- | --- | --- | --- |\n"
)


def record(lens, seat):
    return (
        "---\nlens: %s\nseat: %s\njob: A job\nquestion: A question?\n"
        "verdict: seat\nscope: A scope\nchecked: 2026-11-19\n---\n\n# %s\n" % (lens, seat, lens)
    )


def profile(slug, lens=None, extra=""):
    lens = lens or LENSES[slug][0]
    return (
        "# %s\n\nIts record is [the record](../../../kitchen/vetting/%s.md).\n\n"
        "## What it argues\n\n- One thing.\n%s" % (lens, slug, extra)
    )


def row(slug, lens=None, seat=None):
    lens = lens or LENSES[slug][0]
    seat = seat or LENSES[slug][1]
    return "| [%s](%s/PROFILE.md) | %s | A job | When it fits |\n" % (lens, slug, seat)


def run(*args):
    return subprocess.run(
        [sys.executable, SCRIPT, *args], capture_output=True, text=True, check=False
    )


class CheckProfilesTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = self._tmp.name
        self.write("kitchen/council.md", ROSTER)
        for slug, (lens, seat) in LENSES.items():
            self.write("kitchen/vetting/%s.md" % slug, record(lens, seat))
            self.write("agents/profiles/%s/PROFILE.md" % slug, profile(slug))
        self.write_index(row("alpha-heat") + row("beta-spice"))

    def write(self, relative, content):
        target = os.path.join(self.root, relative)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(content)

    def write_index(self, rows):
        self.write("agents/profiles/INDEX.md", INDEX_HEAD + rows)

    def check(self):
        return run(self.root)

    def assert_fails_with(self, *lines):
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for line in lines:
            self.assertIn(line + "\n", result.stdout)
        return result

    # Passing

    def test_matching_tree_passes(self):
        result = self.check()
        self.assertEqual(
            (result.returncode, result.stdout, result.stderr),
            (0, "profiles checked: 2 profiles\n", ""),
        )

    def test_this_repository_passes(self):
        result = run()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "profiles checked: 14 profiles\n")

    def test_usage_error_exits_2(self):
        result = run("one", "two")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr, "usage: check-profiles.py [repository-root]\n")

    # The folders and the INDEX rows

    def test_profile_folder_without_an_index_row_fails(self):
        self.write_index(row("alpha-heat"))
        self.assert_fails_with("agents/profiles/INDEX.md: beta-spice: no row for this profile")

    def test_index_row_without_a_profile_folder_fails(self):
        self.write_index(row("alpha-heat") + row("beta-spice") + row("gamma-acid", "Gamma acid lens", "core"))
        self.assert_fails_with(
            "agents/profiles/INDEX.md: gamma-acid: row names no folder agents/profiles/gamma-acid"
        )

    def test_index_row_left_after_its_folder_is_removed_fails(self):
        shutil.rmtree(os.path.join(self.root, "agents/profiles/beta-spice"))
        self.assert_fails_with(
            "agents/profiles/INDEX.md: beta-spice: row names no folder agents/profiles/beta-spice",
            "kitchen/council.md: beta-spice: seated, but agents/profiles/beta-spice/PROFILE.md is missing",
        )

    def test_two_rows_for_one_folder_fail(self):
        self.write_index(row("alpha-heat") + row("beta-spice") + row("beta-spice"))
        self.assert_fails_with("agents/profiles/INDEX.md: beta-spice: more than one row")

    def test_malformed_member_row_fails(self):
        self.write_index(row("alpha-heat") + row("beta-spice") + "| [Beta spice lens](beta-spice) | x |\n")
        self.assert_fails_with(
            "agents/profiles/INDEX.md: line 7: a member row must start "
            "| [<lens>](<slug>/PROFILE.md) | <seat> |"
        )

    def test_missing_index_fails(self):
        os.remove(os.path.join(self.root, "agents/profiles/INDEX.md"))
        self.assert_fails_with(
            "agents/profiles/INDEX.md: file is missing or cannot be read as UTF-8 text"
        )

    def test_index_lens_or_seat_that_differs_from_the_record_fails(self):
        self.write_index(row("alpha-heat", "Alpha warmth lens") + row("beta-spice", seat="core"))
        self.assert_fails_with(
            "agents/profiles/INDEX.md: alpha-heat: lens differs from its record",
            "agents/profiles/INDEX.md: beta-spice: seat differs from its record",
        )

    # The roster

    def test_seated_lens_without_a_profile_fails(self):
        shutil.rmtree(os.path.join(self.root, "agents/profiles/alpha-heat"))
        self.write_index(row("beta-spice"))
        self.assert_fails_with(
            "kitchen/council.md: alpha-heat: seated, but agents/profiles/alpha-heat/PROFILE.md is missing"
        )

    def test_profile_for_a_lens_the_roster_does_not_seat_fails(self):
        self.write("kitchen/council.md", ROSTER.replace(
            "### [Beta spice lens](vetting/beta-spice.md)\n\n- **Job:** Spice\n", ""))
        self.assert_fails_with(
            "agents/profiles/beta-spice: beta-spice is not seated in kitchen/council.md"
        )

    def test_folder_without_a_profile_file_fails(self):
        os.remove(os.path.join(self.root, "agents/profiles/beta-spice/PROFILE.md"))
        self.write("agents/profiles/beta-spice/notes.md", "# Notes\n")
        self.assert_fails_with("agents/profiles/beta-spice: holds no PROFILE.md")

    # The link to the record

    def test_profile_without_a_link_to_its_record_fails(self):
        self.write("agents/profiles/beta-spice/PROFILE.md", "# Beta spice lens\n\nNo link here.\n")
        self.assert_fails_with(
            "agents/profiles/beta-spice/PROFILE.md: no link to its record, "
            "../../../kitchen/vetting/beta-spice.md"
        )

    def test_profile_that_links_another_lens_record_fails(self):
        self.write(
            "agents/profiles/beta-spice/PROFILE.md",
            "# Beta spice lens\n\n[Record](../../../kitchen/vetting/alpha-heat.md)\n",
        )
        self.assert_fails_with(
            "agents/profiles/beta-spice/PROFILE.md: no link to its record, "
            "../../../kitchen/vetting/beta-spice.md"
        )

    def test_link_with_a_wrong_depth_fails(self):
        self.write(
            "agents/profiles/beta-spice/PROFILE.md",
            "# Beta spice lens\n\n[Record](../../kitchen/vetting/beta-spice.md)\n",
        )
        self.assert_fails_with(
            "agents/profiles/beta-spice/PROFILE.md: no link to its record, "
            "../../../kitchen/vetting/beta-spice.md"
        )

    def test_link_to_a_record_that_is_not_there_fails(self):
        os.remove(os.path.join(self.root, "kitchen/vetting/beta-spice.md"))
        self.assert_fails_with(
            "agents/profiles/beta-spice/PROFILE.md: its link to kitchen/vetting/beta-spice.md leads to no file"
        )

    # What a profile holds

    def test_title_that_differs_from_the_record_fails(self):
        self.write("agents/profiles/beta-spice/PROFILE.md", profile("beta-spice", "Beta pepper lens"))
        self.assert_fails_with(
            "agents/profiles/beta-spice/PROFILE.md: the first line must be the title "
            "# Beta spice lens, the record's lens"
        )

    def test_web_link_quote_or_blockquote_in_a_profile_fails(self):
        cases = {
            "- See https://example.invalid/page.\n": "a profile holds no web link",
            '- It says "always".\n': "double quotation marks and blockquotes are not allowed",
            "> A quoted line.\n": "double quotation marks and blockquotes are not allowed",
        }
        for extra, message in cases.items():
            with self.subTest(extra=extra):
                self.write("agents/profiles/beta-spice/PROFILE.md", profile("beta-spice", extra=extra))
                self.assert_fails_with("agents/profiles/beta-spice/PROFILE.md: line 8: " + message)


if __name__ == "__main__":
    unittest.main()
