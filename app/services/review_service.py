from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from app.models.document import Document, DocumentStatus
from app.models.report import Report
from app.models.grade import Grade


class ReviewService:
    def confirmed_rows(self, db, document_id, user_id):
        document = db.query(Document).filter_by(id=document_id, user_id=user_id).first()
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")
        if document.report is None:
            raise HTTPException(status_code=404, detail="Report not confirmed")
        return [{"subject_name": grade.subject_name, "credits": grade.credits or 1,
                 "score": float(grade.score)} for grade in document.report.grades]

    def confirm(self, db, document_id, user_id, data):
        try:
            document = db.query(Document).filter_by(id=document_id, user_id=user_id).with_for_update().first()
            if document is None:
                raise HTTPException(status_code=404, detail="Document not found")
            if document.report is not None:
                raise HTTPException(status_code=409, detail="Report already confirmed")
            report = Report(
                document_id=document_id, period_type=data.period_type,
                academic_year=data.academic_year or "نامشخص", semester=data.semester,
            )
            report.grades = [Grade(
                subject_name=row.subject_name, raw_subject_name=row.subject_name,
                score=row.score, credits=row.credits,
            ) for row in data.rows]
            db.add(report)
            document.status = DocumentStatus.PROCESSED
            db.commit()
            return {"confirmed": True, "document_id": document_id, "saved_rows": len(data.rows)}
        except HTTPException:
            db.rollback()
            raise
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(status_code=409, detail="Report already confirmed") from exc
        except Exception:
            db.rollback()
            raise
