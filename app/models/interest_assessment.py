from datetime import datetime
from sqlalchemy import Column, Integer, BigInteger, String, JSON, DateTime, ForeignKey, UniqueConstraint
from app.core.database import Base


class InterestAssessmentResult(Base):
    __tablename__ = 'interest_assessment_results'
    __table_args__ = (UniqueConstraint('user_id', 'attempt_id'),)
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    attempt_id = Column(String(36), nullable=False)
    bank_version = Column(String(30), nullable=False)
    result = Column(JSON, nullable=False)
    completed_at = Column(DateTime, nullable=False, default=datetime.utcnow)
