from datetime import datetime
import enum

from sqlalchemy import (
    Integer,
    DateTime,
    ForeignKey,
    Enum,
    JSON,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AnalysisType(str, enum.Enum):
    AVERAGE = "average"
    BEST_WORST = "best_worst"
    TREND = "trend"


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    report_id: Mapped[int | None] = mapped_column(
        ForeignKey("reports.id", ondelete="CASCADE"), nullable=True, index=True
    )

    analysis_type: Mapped[AnalysisType] = mapped_column(
        Enum(
            AnalysisType,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            name="analysis_type",
        ),
        nullable=False,
    )

    results: Mapped[dict] = mapped_column(JSON, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="analyses")

    report: Mapped["Report | None"] = relationship(back_populates="analyses")
