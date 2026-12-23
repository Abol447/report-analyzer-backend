from datetime import datetime
from sqlalchemy import Column, Integer, BigInteger, SmallInteger, String, Text, Numeric, DateTime, ForeignKey, UniqueConstraint, CheckConstraint, Index
from sqlalchemy.orm import relationship
from app.core.database import Base

ID = BigInteger().with_variant(Integer, 'sqlite')


class CareerSubmission(Base):
    __tablename__ = 'career_submissions'
    __table_args__ = (
        UniqueConstraint('user_id', 'revision'),
        CheckConstraint('age BETWEEN 15 AND 90'),
        CheckConstraint('revision > 0'),
        CheckConstraint("gender IN ('Male','Female','Other')"),
        CheckConstraint("highest_qualification IN ('High School','Associate','Bachelor''s','Master''s','PhD')"),
        CheckConstraint("preferred_work_style IN ('Remote','Hybrid','On-site')"),
        CheckConstraint("work_type_interest IN ('Full-time','Part-time','Freelance','Internship')"),
        CheckConstraint("willing_to_relocate IN ('Yes','No','Maybe')"),
        CheckConstraint('average_scale IN (4,20,100) AND average_value >= 0 AND average_value <= average_scale'),
    )
    id = Column(ID, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    revision = Column(Integer, nullable=False)
    assessment_id = Column(ID, ForeignKey('interest_assessment_results.id', ondelete='RESTRICT'), nullable=True)
    form_version = Column(SmallInteger, nullable=False, default=1)
    age = Column(SmallInteger, nullable=False)
    gender = Column(String(10), nullable=False)
    location = Column(String(255), nullable=False)
    highest_qualification = Column(String(30), nullable=False)
    stream = Column(String(255), nullable=False)
    current_academic_level = Column(String(255), nullable=False)
    average_value = Column(Numeric(5, 2), nullable=False)
    average_scale = Column(Numeric(5, 2), nullable=False)
    preferred_work_style = Column(String(20), nullable=False)
    work_type_interest = Column(String(20), nullable=False)
    willing_to_relocate = Column(String(10), nullable=False)
    past_jobs_internships = Column(Text)
    achievements = Column(Text)
    target_career_path = Column(String(500), nullable=False)
    confirmed_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    skills = relationship('CareerSkill', cascade='all, delete-orphan', order_by='CareerSkill.position')
    languages = relationship('CareerLanguage', cascade='all, delete-orphan', order_by='CareerLanguage.position')
    certifications = relationship('CareerCertification', cascade='all, delete-orphan', order_by='CareerCertification.position')
    interests = relationship('CareerInterest', cascade='all, delete-orphan', order_by='CareerInterest.position')


class CareerSkill(Base):
    __tablename__ = 'career_submission_skills'
    __table_args__ = (UniqueConstraint('submission_id', 'category', 'normalized_name'), UniqueConstraint('submission_id', 'category', 'position'), CheckConstraint('position >= 0'), CheckConstraint("category IN ('technical','soft','gained')"), Index('ix_career_skill_name', 'category', 'normalized_name'))
    id = Column(ID, primary_key=True)
    submission_id = Column(ID, ForeignKey('career_submissions.id', ondelete='CASCADE'), nullable=False)
    category = Column(String(10), nullable=False)
    name = Column(String(255), nullable=False)
    normalized_name = Column(String(255), nullable=False)
    position = Column(SmallInteger, nullable=False)


class CareerLanguage(Base):
    __tablename__ = 'career_submission_languages'
    __table_args__ = (UniqueConstraint('submission_id', 'normalized_name'), UniqueConstraint('submission_id', 'position'), CheckConstraint('position >= 0'))
    id = Column(ID, primary_key=True)
    submission_id = Column(ID, ForeignKey('career_submissions.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(100), nullable=False)
    normalized_name = Column(String(100), nullable=False, index=True)
    position = Column(SmallInteger, nullable=False)


class CareerInterest(Base):
    __tablename__ = 'career_submission_interests'
    __table_args__ = (UniqueConstraint('submission_id', 'normalized_name'), UniqueConstraint('submission_id', 'position'), CheckConstraint('position >= 0'))
    id = Column(ID, primary_key=True)
    submission_id = Column(ID, ForeignKey('career_submissions.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(255), nullable=False)
    normalized_name = Column(String(255), nullable=False, index=True)
    position = Column(SmallInteger, nullable=False)


class CareerCertification(Base):
    __tablename__ = 'career_submission_certifications'
    __table_args__ = (UniqueConstraint('submission_id', 'position'), CheckConstraint('position >= 0'))
    id = Column(ID, primary_key=True)
    submission_id = Column(ID, ForeignKey('career_submissions.id', ondelete='CASCADE'), nullable=False)
    title = Column(String(500), nullable=False)
    position = Column(SmallInteger, nullable=False)
