from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    CheckConstraint,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ReportPeriodType(str, Enum):
    SEMESTER = "semester"
    ANNUAL = "annual"


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True)

    document_id: Mapped[int] = mapped_column(
        ForeignKey(
            "documents.id",
            ondelete="CASCADE",
        ),
        unique=True,
        nullable=False,
    )

    period_type: Mapped[ReportPeriodType] = mapped_column(
        SQLEnum(
            ReportPeriodType,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            name="report_period_type",
        ),
        nullable=False,
    )

    academic_year: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    semester: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    official_average: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 2),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow,
        nullable=False,
    )

    document: Mapped["Document"] = relationship(back_populates="report")

    grades: Mapped[list["Grade"]] = relationship(
        back_populates="report",
        cascade="all, delete-orphan",
        order_by="Grade.id",
    )

    analyses: Mapped[list["Analysis"]] = relationship(
        back_populates="report", cascade="all, delete-orphan"
    )
