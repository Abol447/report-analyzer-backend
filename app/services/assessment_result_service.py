from copy import deepcopy
from uuid import uuid4
from fastapi import HTTPException
from app.models.user import User
from app.models.interest_assessment import InterestAssessmentResult
from app.services.interest_assessment_service import evaluate, question_bank


def serialized_result(record):
    result = deepcopy(record.result)
    result.update(assessment_id=record.id, persisted=True, completed_at=record.completed_at.isoformat())
    return result


def owned_result(db, user_id, assessment_id):
    record = db.query(InterestAssessmentResult).filter_by(id=assessment_id, user_id=user_id).first()
    if record is None:
        raise HTTPException(409, 'Complete assessment before saving career profile')
    return record


def latest_result(db, user_id):
    return db.query(InterestAssessmentResult).filter_by(user_id=user_id, bank_version=question_bank()['version']).order_by(InterestAssessmentResult.id.desc()).first()


def complete_assessment(db, user_id, submission):
    result = evaluate(submission)
    attempt_id = str(submission.attempt_id or uuid4())
    try:
        db.query(User).filter_by(id=user_id).with_for_update().one()
        existing = db.query(InterestAssessmentResult).filter_by(user_id=user_id, attempt_id=attempt_id).with_for_update().first()
        if existing:
            if existing.result != result:
                raise HTTPException(409, 'Assessment attempt already completed')
            return serialized_result(existing)
        record = InterestAssessmentResult(user_id=user_id, attempt_id=attempt_id, bank_version=submission.bank_version, result=result)
        db.add(record)
        db.commit()
        return serialized_result(record)
    except Exception:
        db.rollback()
        raise
