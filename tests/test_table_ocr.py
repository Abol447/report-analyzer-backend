import unittest
from app.services.processing.table_ocr import parse_number, normalize_name
from benchmark_ocr import evaluate


class OCRContractTests(unittest.TestCase):
    def test_full_page_with_student_info_and_outer_frame(self):
        from pathlib import Path
        from app.services.processing.image_extractor import ImageExtractor
        from app.services.processing.table_ocr import TableOCR, report_rows
        sample = Path("uploads/documents/790115e659c84fb8b6f690fcfc3535ef.jfif")
        if not sample.exists():
            self.skipTest("Local full-page fixture is unavailable")
        result = TableOCR(ImageExtractor()).run(str(sample))
        rows = report_rows(result)
        self.assertEqual(len(rows), 14)
        self.assertEqual(result["score_column"], "final_grade")
        self.assertTrue(rows[0]["subject_name"])
        self.assertEqual(rows[0]["credits"], 3)
        self.assertTrue(any(row["score"] is not None for row in rows))
        for row in rows:
            self.assertEqual(set(row), {"subject_name", "credits", "score"})

    def test_unreadable_headers_are_not_blindly_accepted(self):
        import numpy as np
        from app.services.processing.table_layout import locate_credits_table
        gray = np.full((300, 600), 255, dtype=np.uint8)
        ink = np.zeros_like(gray)
        self.assertIsNone(locate_credits_table(
            gray, ink, [0, 30, 60, 90, 300, 500, 550, 590],
            lambda *args: "",
        ))

    def test_numbers(self):
        self.assertEqual(parse_number("۸/۷۵", 20), 8.75)
        self.assertEqual(parse_number("١٤٫٢٥", 20), 14.25)
        for raw in ("۲۳۰", "۳۰", "-2", "x12", ""):
            self.assertIsNone(parse_number(raw, 20))

    def test_subject_normalization(self):
        self.assertEqual(normalize_name("رياضي ۲"), normalize_name("ریاضی"))

    def test_evaluation_penalizes_missing_extra_and_wrong_rows(self):
        expected = [{"subject_name": "فارسی", "score": 12, "credits": 2}]
        self.assertEqual(evaluate(expected, [])["accuracy_percent"]["complete_row"], 0)
        self.assertEqual(evaluate(expected, expected * 2)["accuracy_percent"]["complete_row"], 50)
        wrong = [{"subject_name": "فارسی", "score": 13, "credits": 2}]
        report = evaluate(expected, wrong)
        self.assertEqual(report["accuracy_percent"]["complete_row"], 0)
        self.assertEqual(report["accuracy_percent"]["subject_name"], 100)


    def test_missing_credits_default_to_one(self):
        from app.services.processing.table_ocr import report_rows
        for row in (
            {"subject_name": "Example", "score": 12},
            {"subject_name": "Example", "score": 12, "credits": None},
            {"subject_name": "Example", "score": 12, "credits": 0},
        ):
            self.assertEqual(report_rows({"rows": [row]}), [
                {"subject_name": "Example", "credits": 1, "score": 12}
            ])

    def test_existing_credits_are_preserved(self):
        from app.services.processing.table_ocr import report_rows
        result = report_rows({"rows": [
            {"subject_name": "Example", "credits": 4, "score": 16, "issues": []}
        ]})
        self.assertEqual(result, [{"subject_name": "Example", "credits": 4, "score": 16}])

    def test_compact_layout_without_credits(self):
        from pathlib import Path
        from app.services.processing.image_extractor import ImageExtractor
        from app.services.processing.table_ocr import TableOCR, report_rows
        sample = Path("uploads/documents/ef8bfbca86ca4dafab890dab61130d71.jpg")
        if not sample.exists():
            self.skipTest("Local compact-layout image is unavailable")
        result = TableOCR(ImageExtractor()).run(str(sample))
        rows = report_rows(result)
        self.assertEqual(result["score_column"], "annual_grade")
        self.assertEqual(len(rows), 11)
        for row in rows:
            self.assertEqual(set(row), {"subject_name", "credits", "score"})
            self.assertTrue(row["subject_name"])
            self.assertEqual(row["credits"], 1)
            self.assertIsNotNone(row["score"])
            self.assertTrue(0 <= row["score"] <= 20)
