from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Grade(Base):
    __tablename__ = "grades"

    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 20", name="ck_grade_score_range"),
        CheckConstraint(
            "credits IS NULL OR credits > 0", name="ck_grade_credits_positive"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    report_id: Mapped[int] = mapped_column(
        ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True
    )

    raw_subject_name: Mapped[str] = mapped_column(String(255), nullable=False)

    subject_name: Mapped[str] = mapped_column(String(255), nullable=False)

    score: Mapped[Decimal] = mapped_column(Numeric(4, 2), nullable=False)

    credits: Mapped[int | None] = mapped_column(Integer, nullable=True)

    report: Mapped["Report"] = relationship(back_populates="grades")
