import logging
from pathlib import Path

from fastapi import HTTPException, status

from app.services.processing.image_extractor import ImageExtractor

from app.services.processing.table_ocr import TableOCR, report_rows

logger = logging.getLogger(__name__)


class OCRService:

    def __init__(self, image_extractor: ImageExtractor):
        self.image_extractor = image_extractor

    def extract_from_image(self, image_path: str) -> list[dict]:

        try:
            path = Path(image_path)

            if not path.exists():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Image file not found"
                )

            if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".jfif"}:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Unsupported image format",
                )

            result = TableOCR(self.image_extractor).run(str(path))
            return report_rows(result)

        except HTTPException:
            raise

        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        except Exception:
            logger.exception("Failed to extract text from image: %s", image_path)

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process image with OCR",
            )
