"""Locate a report grid independently of the student-info boxes and page frame."""
import re
from difflib import SequenceMatcher

import cv2
import numpy as np


def clusters(values, gap):
    return [part for part in np.split(values, np.where(np.diff(values) > gap)[0] + 1) if len(part)]


def clean_header(text):
    text = text.replace("ي", "ی").replace("ك", "ک")
    return re.sub(r"[\u064b-\u065f\u200c\u200e\u200f]", "", text)


def locate_credits_table(gray, ink, boundaries, recognize):
    """Require matching cell labels before assigning score/credit/name positions.

    The rightmost vertical line can be the page frame rather than a table edge.
    Likewise, the first horizontal line can belong to a student-info box.
    Search bounded header bands and verify the individual cells instead.
    """
    height, width = gray.shape
    margin = max(2, round(width / 400))
    horizontal = cv2.morphologyEx(
        ink, cv2.MORPH_OPEN, np.ones((1, max(30, width // 4)), np.uint8)
    )
    positions = np.where((horizontal > 0).sum(axis=1) > width * 0.4)[0]
    rules = [int(np.mean(part)) for part in clusters(positions, 3)]
    vertical = cv2.morphologyEx(
        ink, cv2.MORPH_OPEN, np.ones((max(30, height // 5), 1), np.uint8)
    )
    for header_top, header_bottom in zip(rules, rules[1:]):
        if not max(12, height * 0.025) <= header_bottom - header_top <= height * 0.2:
            continue
        if header_top > height * 0.6:
            continue
        for index in range(2, len(boundaries) - 3):
            name_left, name_right = boundaries[index:index + 2]
            if name_left < width * 0.45 or name_right - name_left < width * 0.12:
                continue

            def label(left, right, scale=4, psm=6):
                cell = gray[header_top + margin:header_bottom - margin,
                            left + margin:right - margin]
                return clean_header(recognize(cell, scale, psm))

            name = label(name_left, name_right)
            if "نام" not in name or "درس" not in name:
                name = label(name_left, name_right, 3, 7)
            if "نام" not in name or "درس" not in name:
                continue
            credit_left = boundaries[index - 1]
            if "واحد" not in label(credit_left, name_left):
                continue
            score_left = boundaries[index - 2]
            score = label(score_left, credit_left)
            if not any(SequenceMatcher(None, word, "نمره").ratio() >= 0.75
                       for word in score.split()):
                continue
            code_right = boundaries[index + 2]
            row_right = boundaries[index + 3]
            if "کد" not in label(name_right, code_right).replace(" ", ""):
                continue
            # Shared vertical spans bound this grid, excluding the footer and other boxes.
            left_span = np.any(vertical[:, name_left - 1:name_left + 2] > 0, axis=1)
            right_span = np.any(vertical[:, name_right - 1:name_right + 2] > 0, axis=1)
            spans = clusters(np.where(left_span & right_span)[0], max(3, height // 100))
            spans = [span for span in spans if span[0] <= header_bottom + margin
                     and span[-1] >= header_bottom + height * 0.1]
            if not spans:
                continue
            bottom = int(min(spans, key=lambda span: abs(int(span[0]) - header_top))[-1])
            return {
                "grade_left": score_left, "credits_left": credit_left,
                "subject_left": name_left, "code_left": name_right,
                "row_left": code_right, "right": row_right,
                "top": header_bottom + 1, "bottom": bottom,
            }
    return None
