from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.document_repository import DocumentRepository
from app.services.processing.ocr_service import OCRService
from app.api.dependencies.processing import get_ocr_service
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/ocr", tags=["OCR"])


@router.post("/extract/{document_id}")
def extract_document_text(
    document_id: int,
    db: Session = Depends(get_db),
    ocr_service: OCRService = Depends(get_ocr_service),
    user=Depends(get_current_user),
):
    document = DocumentRepository().get_by_id(db=db, obj_id=document_id)
    if document is None or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return ocr_service.extract_from_image(document.storage_key)
