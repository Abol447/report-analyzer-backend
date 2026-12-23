import uuid
import logging

from pathlib import Path
from sqlalchemy.orm import Session

from fastapi import HTTPException, status

from app.repositories.document_repository import DocumentRepository
from app.schemas.document import DocumentCreate, DocumentDBCreate
from app.core.config import settings

logger = logging.getLogger(__name__)


class DocumentService:

    def __init__(self, repo: DocumentRepository):
        self.repo = repo

    async def create_document(self, db: Session, data_in: DocumentCreate, user_id: int):

        file = data_in.file
        file_path = None

        try:

            extension = Path(file.filename or "").suffix.lower()

            allowed_extensions = {
                    ".pdf",
                    ".jpg",
                    ".jpeg",
                    ".png",
                    ".jfif"
                }

            if extension not in allowed_extensions:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Unsupported file type",
                )

            file_type = "pdf" if extension == ".pdf" else "image"

            stored_filename = f"{uuid.uuid4().hex}{extension}"

            upload_dir = settings.UPLOAD_DIR
            upload_dir.mkdir(parents=True, exist_ok=True)

            file_path = upload_dir / stored_filename

            file_size = 0

            with file_path.open("wb") as buffer:

                while chunk := await file.read(1024 * 1024):

                    file_size += len(chunk)

                    if file_size > settings.MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail="File is too large",
                        )

                    buffer.write(chunk)

            if file_size == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="File is empty"
                )

            document_data = DocumentDBCreate(
                user_id=user_id,
                original_filename=file.filename,
                file_type=file_type,
                mime_type=file.content_type or "application/octet-stream",
                file_size=file_size,
                storage_key=str(file_path),
                status="uploaded",
            )

            document = self.repo.create(db=db, obj_in=document_data)

            return document

        except HTTPException:
            if file_path:
                file_path.unlink(missing_ok=True)
            db.rollback()
            raise

        except Exception:
            if file_path:
                file_path.unlink(missing_ok=True)

            db.rollback()

            logger.exception("Failed to upload document")

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload document",
            )

        finally:
            await file.close()

    def delete_document(self, db: Session, document_id: int):

        try:

            document = self.repo.get_by_id(db=db, obj_id=document_id)

            if not document:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Document not found",
                )

            file_path = Path(document.storage_key)

            db.delete(document)
            db.commit()
            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                logger.exception("Document deleted; could not remove file: %s", file_path)

            return {
                "message": "Document deleted successfully",
                "document_id": document_id,
            }

        except HTTPException:
            db.rollback()
            raise

        except Exception:
            db.rollback()

            logger.exception(f"Failed to delete document with id {document_id}")

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete document",
            )
