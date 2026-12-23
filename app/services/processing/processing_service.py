from app.services.processing.image_extractor import ImageExtractor
from app.services.processing.ocr_service import OCRService


def get_ocr_service() -> OCRService:
    image_extractor = ImageExtractor()

    return OCRService(image_extractor=image_extractor)
