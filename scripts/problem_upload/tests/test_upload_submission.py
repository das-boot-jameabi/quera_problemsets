"""Unit tests for scripts/problem_upload/upload_submission.py (no browser needed)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import upload_submission as up  # noqa: E402


class StatusParsingTests(unittest.TestCase):
    def test_accepts_score_100_persian_digits(self):
        self.assertEqual(up.classify_status("۱۰۰"), ("accepted", 100))

    def test_rejects_low_score(self):
        self.assertEqual(up.classify_status("۵۰"), ("rejected", 50))

    def test_pending_not_judged(self):
        self.assertEqual(up.classify_status("داوری نشده"), ("pending", None))

    def test_rejected_verdict_text(self):
        self.assertEqual(up.classify_status("خطای کامپایل"), ("rejected", None))

    def test_unknown_empty(self):
        self.assertEqual(up.classify_status(""), ("unknown", None))

    def test_extract_from_submissions_table(self):
        text = (
            "\n\tزمان ارسال\tنوع فایل\tوضعیت\t\n"
            "\t۱۲ دی ۱۴۰۵، ۰:۲۹\tC++\t۱۰۰\t\n"
            "جامعه توسعه‌دهندگان ایران\n"
        )
        self.assertEqual(up.extract_submission_status(text), ("accepted", 100))

    def test_extract_pending_row(self):
        text = (
            "زمان ارسال\tنوع فایل\tوضعیت\n"
            "۱۲ دی ۱۴۰۵، ۰:۲۹\tC++\tداوری نشده\n"
        )
        self.assertEqual(up.extract_submission_status(text), ("pending", None))

    def test_extract_missing_table(self):
        self.assertEqual(up.extract_submission_status("صفحه بدون جدول"), ("unknown", None))


class LanguageResolutionTests(unittest.TestCase):
    def test_default_prefers_cxx(self):
        with tempfile.TemporaryDirectory() as tmp:
            problem = Path(tmp)
            (problem / "py").mkdir()
            (problem / "py" / "main.py").write_text("print(1)\n", encoding="utf-8")
            (problem / "cxx").mkdir()
            (problem / "cxx" / "main.cpp").write_text("int main(){}\n", encoding="utf-8")
            self.assertEqual(up.resolve_language(problem, None), "cxx")

    def test_requested_missing_source_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            problem = Path(tmp)
            with self.assertRaises(ValueError):
                up.resolve_language(problem, "cxx")

    def test_unknown_language_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                up.resolve_language(Path(tmp), "cobol")

    def test_resolve_source(self):
        problem = Path("/repo/p3539")
        self.assertEqual(up.resolve_source(problem, "cxx"), problem / "cxx" / "main.cpp")


if __name__ == "__main__":
    unittest.main()
