import json
import logging
import re
from pathlib import Path

import cv2
import numpy as np
import pytesseract

from pytesseract import Output

logger = logging.getLogger(__name__)


class MultiPassOCR:
    """
    اجرای چندباره OCR با روش‌های مختلف پردازش تصویر
    و مقایسه نتایج به‌دست‌آمده.
    """

    def __init__(self, image_extractor):
        self.image_extractor = image_extractor

    @staticmethod
    def resize_image(image: np.ndarray, scale: float) -> np.ndarray:
        height, width = image.shape[:2]

        return cv2.resize(
            image,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_CUBIC,
        )

    @staticmethod
    def create_variants(image: np.ndarray) -> list:
        """
        ساخت ۱۰ نسخه متفاوت از تصویر برای OCR.
        """

        # تبدیل به خاکستری
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        variants = []

        # 1. تصویر خاکستری
        variants.append(
            {"name": "grayscale", "image": gray, "config": "--oem 3 --psm 6"}
        )

        # 2. آستانه‌گذاری Otsu
        _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        variants.append({"name": "otsu", "image": otsu, "config": "--oem 3 --psm 6"})

        # 3. Adaptive Threshold
        adaptive = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
        )
        variants.append(
            {
                "name": "adaptive_threshold",
                "image": adaptive,
                "config": "--oem 3 --psm 6",
            }
        )

        # 4. بزرگ‌نمایی ۲ برابر
        resized_2x = MultiPassOCR.resize_image(gray, 2)
        variants.append(
            {"name": "resize_2x", "image": resized_2x, "config": "--oem 3 --psm 6"}
        )

        # 5. بزرگ‌نمایی ۳ برابر
        resized_3x = MultiPassOCR.resize_image(gray, 3)
        variants.append(
            {"name": "resize_3x", "image": resized_3x, "config": "--oem 3 --psm 6"}
        )

        # 6. حذف نویز
        denoised = cv2.fastNlMeansDenoising(
            gray, None, h=10, templateWindowSize=7, searchWindowSize=21
        )
        variants.append(
            {"name": "denoised", "image": denoised, "config": "--oem 3 --psm 6"}
        )

        # 7. افزایش کنتراست با CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        variants.append(
            {"name": "clahe", "image": enhanced, "config": "--oem 3 --psm 6"}
        )

        # 8. تصویر معکوس
        inverted = cv2.bitwise_not(otsu)
        variants.append(
            {"name": "inverted", "image": inverted, "config": "--oem 3 --psm 6"}
        )

        # 9. افزایش وضوح با Sharpening
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])

        sharpened = cv2.filter2D(gray, -1, kernel)

        variants.append(
            {"name": "sharpened", "image": sharpened, "config": "--oem 3 --psm 11"}
        )

        # 10. Morphological Processing
        morph = cv2.morphologyEx(otsu, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))

        variants.append(
            {"name": "morphological", "image": morph, "config": "--oem 3 --psm 11"}
        )

        return variants

    @staticmethod
    def calculate_confidence(data: dict) -> float:
        """
        محاسبه میانگین confidence کلمات تشخیص داده‌شده.
        """

        confidences = []

        for value in data["conf"]:
            try:
                confidence = float(value)

                if confidence >= 0:
                    confidences.append(confidence)

            except (ValueError, TypeError):
                continue

        if not confidences:
            return 0.0

        return round(sum(confidences) / len(confidences), 2)

    @staticmethod
    def clean_text(text: str) -> str:
        """
        حذف فاصله‌های اضافی.
        """

        return re.sub(r"\s+", " ", text).strip()

    def run(self, image_path: str) -> dict:
        """
        اجرای ۱۰ روش OCR و انتخاب بهترین خروجی بر اساس confidence.
        """

        image = self.image_extractor.read_image(image_path)

        if image is None:
            raise ValueError("تصویر قابل خواندن نیست.")

        variants = self.create_variants(image)

        results = []

        for index, variant in enumerate(variants, start=1):
            try:
                data = pytesseract.image_to_data(
                    variant["image"],
                    lang="fas+eng",
                    config=variant["config"],
                    output_type=Output.DICT,
                )

                text = self.clean_text(
                    pytesseract.image_to_string(
                        variant["image"], lang="fas+eng", config=variant["config"]
                    )
                )

                confidence = self.calculate_confidence(data)

                result = {
                    "run": index,
                    "method": variant["name"],
                    "confidence": confidence,
                    "text": text,
                    "config": variant["config"],
                }

                results.append(result)

                logger.info(
                    "OCR run %s | method=%s | confidence=%s",
                    index,
                    variant["name"],
                    confidence,
                )

            except Exception:
                logger.exception("OCR failed for method: %s", variant["name"])

        if not results:
            raise RuntimeError("تمام اجراهای OCR ناموفق بودند.")

        # مرتب‌سازی بر اساس confidence
        results.sort(key=lambda item: item["confidence"], reverse=True)

        best_result = results[0]

        return {
            "best_result": best_result,
            "all_results": results,
            "total_runs": len(results),
        }

    @staticmethod
    def save_results(result: dict, output_path: str) -> None:
        """
        ذخیره تمام خروجی‌ها در فایل JSON.
        """

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=4)
