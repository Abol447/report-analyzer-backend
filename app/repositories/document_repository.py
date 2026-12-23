from app.repositories.CRUDBase import CRUDBase
from app.models.document import Document
from app.schemas.document import DocumentDBCreate, DocumentUpdate


class DocumentRepository(CRUDBase[Document, DocumentDBCreate, DocumentUpdate]):
    def __init__(self):
        super().__init__(Document)
