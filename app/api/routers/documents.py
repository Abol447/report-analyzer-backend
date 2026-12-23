from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.document import DocumentCreate, DocumentResponse
from app.services.document_service import DocumentService
from app.repositories.document_repository import DocumentRepository
from app.dependencies.auth import get_current_user
from app.schemas.review import ConfirmReport
from app.services.review_service import ReviewService

router = APIRouter(prefix="/documents", tags=["Documents"])


def get_document_service():
    repository = DocumentRepository()
    return DocumentService(repository)


@router.post(
    "/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED
)
async def upload_document(
    document_in: DocumentCreate = Depends(DocumentCreate.as_form),
    db: Session = Depends(get_db),
    service: DocumentService = Depends(get_document_service),
    user=Depends(get_current_user),
):
    return await service.create_document(db=db, data_in=document_in, user_id=user.id)


@router.get("", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db), user=Depends(get_current_user)):
    repository = DocumentRepository()
    return db.query(repository.model).filter_by(user_id=user.id).order_by(
        repository.model.created_at.desc()
    ).all()


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    service: DocumentService = Depends(get_document_service),
    user=Depends(get_current_user),
):
    document = service.repo.get_by_id(db=db, obj_id=document_id)
    if document is None or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return service.delete_document(db=db, document_id=document_id)


@router.get("/{document_id}/grades")
def confirmed_grades(document_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return ReviewService().confirmed_rows(db, document_id, user.id)


@router.post("/{document_id}/confirm")
def confirm_report(document_id: int, data: ConfirmReport,
                   db: Session = Depends(get_db), user=Depends(get_current_user)):
    return ReviewService().confirm(db, document_id, user.id, data)
