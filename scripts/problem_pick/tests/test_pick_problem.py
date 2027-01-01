#!/usr/bin/env python3
"""Unit tests for scripts/problem_pick/pick_problem.py (no browser, no network).

Run directly:
    python scripts/problem_pick/tests/test_pick_problem.py
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPTS_DIR / "problem_pick"))

import pick_problem as pick  # noqa: E402


class TakenNumbersTests(unittest.TestCase):
    def test_folders_and_branches_are_taken(self):
        taken = pick.taken_numbers(
            ["p3539", "scripts", "README.md"],
            ["master", "add/p282", "origin/solve/p9", "tests/p10", "scripts/x", "docs/p5"],
        )
        self.assertEqual(taken, {3539, 282, 9, 10})

    def test_non_problem_names_are_ignored(self):
        self.assertEqual(pick.taken_numbers(["pfoo", "p"], ["add/pbar"]), set())


class FirstFreeTests(unittest.TestCase):
    def test_skips_taken_in_table_order(self):
        self.assertEqual(pick.first_free([282, 10162, 616], {282}), 10162)

    def test_none_when_all_taken(self):
        self.assertIsNone(pick.first_free([1, 2], {1, 2}))


class ParseHrefsTests(unittest.TestCase):
    def test_extracts_numbers_in_order_without_duplicates(self):
        hrefs = ["/problemset/282", "/problemset/10162/", "/problemset/282",
                 "/problemset/616?tab=x", "/course/5", None]
        self.assertEqual(pick.parse_hrefs(hrefs), [282, 10162, 616])


if __name__ == "__main__":
    unittest.main(verbosity=2)
