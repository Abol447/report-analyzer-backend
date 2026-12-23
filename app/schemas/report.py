from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

ReportPeriodTypeSchema = Literal["semester", "annual"]


class ReportCreate(BaseModel):
    period_type: ReportPeriodTypeSchema

    academic_year: str = Field(min_length=9, max_length=20)

    semester: int | None = Field(default=None, ge=1)

    official_average: Decimal | None = Field(
        default=None, ge=0, le=20, max_digits=4, decimal_places=2
    )

    @model_validator(mode="after")
    def validate_period(self):
        if self.period_type == "semester" and self.semester is None:
            raise ValueError("Semester is required for semester reports.")

        if self.period_type == "annual" and self.semester is not None:
            raise ValueError("Semester must be null for annual reports.")

        return self


class ReportResponse(BaseModel):
    id: int
    document_id: int
    period_type: ReportPeriodTypeSchema
    academic_year: str
    semester: int | None
    official_average: Decimal | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
