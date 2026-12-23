from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.schemas.interest_assessment import InterestSubmission
from app.services.interest_assessment_service import question_bank
from app.services.assessment_result_service import complete_assessment, latest_result, serialized_result

router = APIRouter(prefix='/assessments/riasec', tags=['Career interests'])


@router.get('/questions')
def questions():
    """Fixed bilingual question bank; no third-party API calls."""
    return question_bank()


@router.post('/evaluate')
def evaluate_answers(submission: InterestSubmission, response: Response, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Persist only complete, confirmed assessments and return their immutable result."""
    response.headers['Cache-Control'] = 'no-store'
    return complete_assessment(db, user.id, submission)


@router.get('/latest')
def latest(response: Response, db: Session = Depends(get_db), user=Depends(get_current_user)):
    response.headers['Cache-Control'] = 'no-store'
    record = latest_result(db, user.id)
    return {'result': serialized_result(record) if record else None}
