from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.career import CareerSubmission
from app.schemas.career import CareerCreate
from app.services.career_service import save_submission, serialize
from app.services.career_export import export_xlsx
from app.services.assessment_result_service import owned_result, serialized_result

router = APIRouter(prefix='/career', tags=['Career'])


@router.get('/submissions')
def history(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return [{'id': row.id, 'revision': row.revision, 'confirmed_at': row.confirmed_at, 'assessment_id': row.assessment_id} for row in db.query(CareerSubmission).filter_by(user_id=user.id).order_by(CareerSubmission.revision.desc()).all()]


@router.post('/submissions', status_code=201)
def create(data: CareerCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return save_submission(db, user.id, data)


@router.get('/submissions/{submission_id}')
def detail(submission_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    row = db.query(CareerSubmission).filter_by(id=submission_id, user_id=user.id).first()
    if row is None:
        raise HTTPException(404, 'Career submission not found')
    return serialize(row)


@router.get('/export')
def download(db: Session = Depends(get_db), user=Depends(get_current_user)):
    row = db.query(CareerSubmission).filter_by(user_id=user.id).order_by(CareerSubmission.revision.desc()).first()
    if row is None:
        raise HTTPException(404, 'Career submission not found')
    assessment = owned_result(db, user.id, row.assessment_id)
    return Response(export_xlsx(serialize(row), serialized_result(assessment)), media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', headers={'Content-Disposition': 'attachment; filename="Career_Dataset.xlsx"', 'Cache-Control': 'no-store'})
