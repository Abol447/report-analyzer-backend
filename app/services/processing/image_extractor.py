from pathlib import Path
import os
import shutil

import cv2
import numpy as np
import pytesseract


class ImageExtractor:

    def __init__(self):
        # If Tesseract is not in PATH, specify its executable path here.
        pytesseract.pytesseract.tesseract_cmd = (
            os.environ.get("TESSERACT_CMD")
            or shutil.which("tesseract")
            or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        )

    def read_image(self, image_path: str) -> np.ndarray:
        """Read an image from disk."""

        path = Path(image_path)

        if not path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        image_bytes = np.fromfile(path, dtype=np.uint8)

        image = cv2.imdecode(image_bytes, cv2.IMREAD_COLOR)

        if image is None:
            raise ValueError("Unable to read image")

        return image

    def preprocess(self, image_path: str) -> np.ndarray:
        """Prepare an image for OCR."""

        # 1. Read image
        image = self.read_image(image_path)

        # 2. Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # 3. Resize image 3 times
        height, width = gray.shape

        gray = cv2.resize(gray, (width * 3, height * 3), interpolation=cv2.INTER_CUBIC)

        # 4. Reduce noise
        denoised = cv2.medianBlur(gray, 3)

        # 5. Binarization using Otsu
        processed = cv2.threshold(
            denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )[1]

        return processed

    def save_processed_image(self, image_path: str, output_path: str) -> str:

        processed = self.preprocess(image_path)

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        success, encoded = cv2.imencode(".png", processed)

        if not success:
            raise ValueError("Could not encode processed image")

        encoded.tofile(str(output))

        return str(output)

    def extract_text(self, image_path: str) -> str:
        """Extract Persian and English text using Tesseract."""

        processed = self.preprocess(image_path)

        text = pytesseract.image_to_string(
            processed, lang="fas+eng", config="--oem 3 --psm 6"
        )

        return text.strip()

    def extract_data(self, image_path: str) -> list[dict]:
        """
        Extract words with their positions and confidence scores.
        """

        processed = self.preprocess(image_path)

        data = pytesseract.image_to_data(
            processed,
            lang="fas+eng",
            config="--oem 3 --psm 6",
            output_type=pytesseract.Output.DICT,
        )

        results = []

        for i, word in enumerate(data["text"]):

            word = word.strip()

            if not word:
                continue

            try:
                confidence = float(data["conf"][i])
            except (ValueError, TypeError):
                confidence = -1

            results.append(
                {
                    "text": word,
                    "confidence": confidence,
                    "left": data["left"][i],
                    "top": data["top"][i],
                    "width": data["width"][i],
                    "height": data["height"][i],
                    "block_num": data["block_num"][i],
                    "par_num": data["par_num"][i],
                    "line_num": data["line_num"][i],
                }
            )

        return results
