"""Extract the supported Persian report-card table without flattening its cells."""
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher

import cv2
import numpy as np
import pytesseract
from app.services.processing.table_layout import locate_credits_table

DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
# Subject vocabulary only: no grades, credits, row ordering or image-specific answers.
SUBJECTS = (
    "فارسی", "نگارش", "زبان خارجی", "تربیت بدنی", "انسان و محیط زیست",
    "تعلیمات دینی (دینی اخلاق و قرآن)", "عربی (ادبیات و علوم انسانی)",
    "علوم و فنون ادبی", "ریاضی و آمار", "جغرافیا", "تاریخ", "جامعه شناسی",
    "روان شناسی", "فلسفه", "کارگاه کارآفرینی و تولید", "انضباط",
    "شیمی", "فیزیک", "زیست شناسی", "هندسه", "حسابان", "آمار و احتمال",
    "دین و زندگی", "سلامت و بهداشت", "هویت اجتماعی", "تفکر و سواد رسانه ای",
)


def normalize_name(text):
    text = unicodedata.normalize("NFKC", text).translate(DIGITS)
    text = text.replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    text = re.sub(r"[\u064b-\u065f\u200e\u200f]", "", text)
    text = re.sub(r"[^آ-ی\s]", " ", text)
    return " ".join(text.split())


def parse_number(text, maximum):
    text = text.translate(DIGITS).strip()
    text = re.sub(r"[\s\u200e\u200f]", "", text).replace("/", ".").replace("٫", ".")
    if not re.fullmatch(r"\d+(?:\.\d{1,2})?", text):
        return None
    number = float(text)
    return number if 0 <= number <= maximum else None


def groups(values, gap):
    return [part for part in np.split(values, np.where(np.diff(values) > gap)[0] + 1) if len(part)]


class TableOCR:
    def __init__(self, image_extractor):
        self.image_extractor = image_extractor

    @staticmethod
    def recognize(cell, scale, psm):
        enlarged = cv2.resize(cell, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        enlarged = cv2.copyMakeBorder(enlarged, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
        return pytesseract.image_to_string(
            enlarged, lang="fas", config=f"--oem 3 --psm {psm}", timeout=20
        ).strip()

    def numeric(self, cell, maximum, integer=False, scales=(3, 2, 4, 5)):
        candidates = []
        # Separate scales recover small Persian glyphs lost at another scale.
        for scale in scales:
            raw = self.recognize(cell, scale, 7)
            value = parse_number(raw, maximum)
            if integer and (value is None or value != int(value) or value < 1):
                value = None
            candidates.append({"raw": raw, "value": value, "scale": scale})
        valid = [item["value"] for item in candidates if item["value"] is not None]
        value = valid[0] if valid else None
        if integer and valid:
            value = Counter(valid).most_common(1)[0][0]
        return (int(value) if integer and value is not None else value), candidates

    def subject(self, cell):
        candidates = [self.recognize(cell, 4, psm) for psm in (7, 13)]
        matches = []
        for raw in candidates:
            normalized = normalize_name(raw)
            if not normalized:
                continue
            for subject in SUBJECTS:
                target = normalize_name(subject)
                prefix = " ".join(normalized.split()[:len(target.split())])
                ratio = max(SequenceMatcher(None, normalized, target).ratio(), 0.98 * SequenceMatcher(None, prefix, target).ratio())
                matches.append((ratio, subject, raw))
        if not matches:
            return None, "", candidates
        ratio, subject, raw = max(matches)
        # Preserve unrecognized names instead of forcing every string into a known subject.
        return (subject if ratio >= 0.78 else normalize_name(raw)), raw, candidates


    def run_without_credits(self, gray, ink, boundaries):
        """Read the compact annual-score table with a combined code/name column."""
        height, width = gray.shape
        edges = list(boundaries)
        if edges and edges[0] > width * 0.02:
            edges.insert(0, 0)
        if edges and edges[-1] < width * 0.99:
            edges.append(width - 1)
        # Six numeric/name columns and a narrow row index, possibly cropped at edges.
        if len(edges) != 8:
            raise ValueError("Unsupported report layout: vertical table columns not found")
        subject_left, subject_right = edges[-3:-1]
        if subject_right - subject_left < width * 0.35:
            raise ValueError("Unsupported report layout: combined subject column not found")
        horizontal = cv2.morphologyEx(
            ink, cv2.MORPH_OPEN, np.ones((1, max(30, width // 4)), np.uint8)
        )
        ys = np.where((horizontal > 0).sum(axis=1) > width * 0.65)[0]
        rules = [int(np.mean(part)) for part in groups(ys, 3)]
        # The first two rules delimit the name header; subsequent pairs delimit rows.
        if len(rules) < 3 or rules[1] > height * 0.3:
            raise ValueError("Unsupported report layout: compact row boundaries not found")
        margin = max(2, round(width / 400))
        header = self.recognize(
            gray[rules[0] + margin:rules[1] - margin,
                 subject_left + margin:subject_right - margin], 3, 7
        )
        if "درس" not in header or "نام" not in header:
            raise ValueError("Unsupported report layout: combined subject header not recognized")
        score_header = self.recognize(
            gray[rules[0] + margin:rules[1] - margin, edges[0]:edges[1] - margin], 3, 6
        )
        if "نمره" not in score_header:
            raise ValueError("Unsupported report layout: annual score header not recognized")
        rows = []
        for lo_rule, hi_rule in zip(rules[1:-1], rules[2:]):
            lo, hi = lo_rule + margin, hi_rule - margin
            if hi <= lo:
                continue
            name_cell = gray[lo:hi, subject_left + margin:subject_right - margin]
            # Empty physical rows are not report subjects.
            if np.count_nonzero(name_cell < 128) < 3:
                continue
            name, raw_name, name_candidates = self.subject(name_cell)
            score, score_candidates = self.numeric(
                gray[lo:hi, edges[0] + margin:edges[1] - margin],
                20, scales=(6, 3, 2, 4, 5)
            )
            issues = ["credits_defaulted"]
            valid = {item["value"] for item in score_candidates if item["value"] is not None}
            if score is None:
                issues.append("score_unreadable")
            elif len(valid) > 1:
                issues.append("score_disagreement")
            if not name:
                issues.append("subject_unreadable")
            rows.append({
                "row": len(rows) + 1, "subject_name": name,
                "raw_subject_name": raw_name, "score": score, "credits": 1,
                "needs_review": len(issues) > 1, "issues": issues,
                "bounds": [subject_left, lo, subject_right, hi],
                "candidates": {"subject": name_candidates, "score": score_candidates, "credits": []},
            })
        if not rows:
            raise ValueError("No report rows detected")
        return {
            "method": "table_cells", "score_column": "annual_grade",
            "rows": rows, "total_rows": len(rows),
            "review_required": any(row["needs_review"] for row in rows),
        }

    def run(self, image_path):
        image = self.image_extractor.read_image(image_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape
        ink = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
        vertical = cv2.morphologyEx(
            ink, cv2.MORPH_OPEN, np.ones((max(30, height // 5), 1), np.uint8)
        )
        xs = np.where((vertical > 0).sum(axis=0) > height * 0.55)[0]
        boundaries = [int(np.mean(part)) for part in groups(xs, 6)]
        if len(boundaries) < 8:
            return self.run_without_credits(gray, ink, boundaries)
        # Supported right-to-left layout: final grade, credits, subject, code, row.
        grade_left, credits_left, subject_left, code_left, row_left, right = boundaries[-6:]
        horizontal = cv2.morphologyEx(
            ink, cv2.MORPH_OPEN, np.ones((1, max(30, width // 4)), np.uint8)
        )
        ys = np.where((horizontal > 0).sum(axis=1) > width * 0.4)[0]
        rules = [int(np.mean(part)) for part in groups(ys, 3)]
        headers = [y for y in rules if height * 0.03 < y < height * 0.3]
        top = headers[0] + 1 if headers else 0
        bottom = height - 3
        localized = False
        # Require the expected headers before assigning meaning to positional columns.
        header = self.recognize(gray[1:top, grade_left + 3:row_left - 3], 2, 6) if top else ""
        if "درس" not in header or "واحد" not in header:
            layout = locate_credits_table(gray, ink, boundaries, self.recognize)
            if layout is None:
                raise ValueError("Unsupported report layout: subject/credits headers not recognized")
            grade_left, credits_left = layout["grade_left"], layout["credits_left"]
            subject_left, code_left = layout["subject_left"], layout["code_left"]
            row_left, right = layout["row_left"], layout["right"]
            top, bottom = layout["top"], layout["bottom"]
            localized = True
        margin = max(2, round(width / 400))
        index_ink = ink[top:bottom, row_left + margin:right - margin]
        occupied = np.where((index_ink > 0).sum(axis=1) > 0)[0] + top
        bands = groups(occupied, max(3, round(height / 150)))
        centers = [(int(band[0]) + int(band[-1])) / 2 for band in bands if len(band) >= 4]
        if len(centers) < 2:
            raise ValueError("No report rows detected")
        row_offset = top + float(np.median(np.diff(centers))) / 2 - centers[0] if localized else 0
        rows = []
        for index, center in enumerate(centers):
            lo = round((centers[index - 1] + center) / 2 + row_offset) if index else top
            hi = round((center + centers[index + 1]) / 2 + row_offset) if index + 1 < len(centers) else round(center + np.median(np.diff(centers)) / 2 + row_offset)
            hi = min(hi, bottom)
            name, raw_name, name_candidates = self.subject(gray[lo:hi, subject_left + margin:code_left - margin])
            score, score_candidates = self.numeric(gray[lo:hi, grade_left + 2 * margin:credits_left - margin], 20)
            credit_cell = gray[lo:hi, credits_left + margin:subject_left - margin]
            if np.count_nonzero(credit_cell < 128) == 0:
                credits, credits_candidates = 1, []
            else:
                credits, credits_candidates = self.numeric(credit_cell, 10, True)
            issues = []
            for field, value, candidates in (
                ("score", score, score_candidates), ("credits", credits, credits_candidates)
            ):
                valid = {item["value"] for item in candidates if item["value"] is not None}
                if value is None:
                    issues.append(f"{field}_unreadable")
                elif len(valid) > 1:
                    issues.append(f"{field}_disagreement")
            if not name:
                issues.append("subject_unreadable")
            rows.append({
                "row": index + 1, "subject_name": name, "raw_subject_name": raw_name,
                "score": score, "credits": credits, "needs_review": bool(issues),
                "issues": issues, "bounds": [subject_left, lo, code_left, hi],
                "candidates": {"subject": name_candidates, "score": score_candidates, "credits": credits_candidates},
            })
        return {"method": "table_cells", "score_column": "final_grade", "rows": rows,
                "total_rows": len(rows), "review_required": any(row["needs_review"] for row in rows)}





def report_rows(result):
    """Public output: only subject, credits and final grade for each row."""
    return [
        {"subject_name": row["subject_name"], "credits": row.get("credits") or 1, "score": row["score"]}
        for row in result["rows"]
    ]
