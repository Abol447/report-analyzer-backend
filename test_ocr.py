"""Extract structured report rows; use --legacy for the old full-page comparison."""
import argparse
import json
from pathlib import Path
from app.services.processing.image_extractor import ImageExtractor
from app.services.processing.multi_pass_ocr import MultiPassOCR
from app.services.processing.table_ocr import TableOCR, report_rows

DEFAULT_IMAGE_PATH = "uploads/documents/2b470378063140eba832daf043da7417.png"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image_path", nargs="?", default=DEFAULT_IMAGE_PATH)
    parser.add_argument("--output", default="uploads/ocr_results/multi_pass_results.json")
    parser.add_argument("--legacy", action="store_true")
    args = parser.parse_args()
    extractor = ImageExtractor()
    engine = MultiPassOCR(extractor) if args.legacy else TableOCR(extractor)
    result = engine.run(args.image_path)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result if args.legacy else report_rows(result), ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved OCR result to {path.resolve()}")


if __name__ == "__main__":
    main()
