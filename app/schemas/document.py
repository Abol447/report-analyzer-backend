from datetime import datetime
from typing import Literal

from fastapi import Form, UploadFile, File
from pydantic import BaseModel, ConfigDict, Field
from app.models.document import DocumentType, DocumentStatus

DocumentTypeSchema = Literal["pdf", "image"]

DocumentStatusSchema = Literal[
    "uploaded",
    "processing",
    "processed",
    "failed",
]


class DocumentDBCreate(BaseModel):
    user_id: int
    original_filename: str
    storage_key: str
    file_type: DocumentType
    mime_type: str
    file_size: int
    status: DocumentStatus = DocumentStatus.UPLOADED


class DocumentResponse(BaseModel):
    id: int

    original_filename: str

    file_type: DocumentTypeSchema

    mime_type: str

    file_size: int = Field(gt=0)

    status: DocumentStatusSchema

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentStatusResponse(BaseModel):
    id: int

    status: DocumentStatusSchema

    model_config = ConfigDict(from_attributes=True)


class DocumentCreate(BaseModel):

    file: UploadFile

    @classmethod
    def as_form(
        cls,
        file: UploadFile = File(...),
    ):
        return cls(file=file)


class DocumentUpdate(BaseModel):

    file: UploadFile | None = None

    @classmethod
    def as_form(
        cls,
        file: UploadFile | None = File(None),
    ):
        return cls(file=file)
