from app.models.user import User
from app.models.career import CareerSubmission, CareerSkill, CareerLanguage, CareerInterest, CareerCertification
from app.schemas.career import normalized
from app.services.assessment_result_service import owned_result
from app.services.interest_assessment_service import question_bank
from fastapi import HTTPException

LIST_FIELDS = {'technical_skills', 'soft_skills', 'gained_skills', 'languages', 'certifications', 'interests'}


def serialize(record):
    result = {column.name: getattr(record, column.name) for column in CareerSubmission.__table__.columns if column.name != 'user_id'}
    for field, category in [('technical_skills', 'technical'), ('soft_skills', 'soft'), ('gained_skills', 'gained')]:
        result[field] = [skill.name for skill in record.skills if skill.category == category]
    result.update(languages=[item.name for item in record.languages], interests=[item.name for item in record.interests], certifications=[item.title for item in record.certifications])
    return result


def save_submission(db, user_id, data):
    try:
        # Serialize revision allocation across concurrent requests for this user.
        db.query(User).filter(User.id == user_id).with_for_update().populate_existing().one()
        assessment = owned_result(db, user_id, data.assessment_id)
        if assessment.bank_version != question_bank()['version']:
            raise HTTPException(409, 'Complete assessment before saving career profile')
        latest = db.query(CareerSubmission.revision).filter_by(user_id=user_id).order_by(CareerSubmission.revision.desc()).with_for_update().first()
        revision = (latest[0] if latest else 0) + 1
        record = CareerSubmission(user_id=user_id, revision=revision, **data.model_dump(exclude=LIST_FIELDS | {'confirmed'}))
        for field, category in [('technical_skills', 'technical'), ('soft_skills', 'soft'), ('gained_skills', 'gained')]:
            record.skills.extend(CareerSkill(category=category, name=name, normalized_name=normalized(name), position=i) for i, name in enumerate(getattr(data, field)))
        for field, model in [('languages', CareerLanguage), ('interests', CareerInterest)]:
            getattr(record, field).extend(model(name=name, normalized_name=normalized(name), position=i) for i, name in enumerate(getattr(data, field)))
        record.certifications = [CareerCertification(title=title, position=i) for i, title in enumerate(data.certifications)]
        db.add(record)
        db.commit()
        return serialize(record)
    except Exception:
        db.rollback()
        raise
