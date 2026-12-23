from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ReviewedGrade(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    subject_name: str = Field(min_length=1, max_length=255)
    credits: int = Field(default=1, gt=0)
    score: Decimal = Field(ge=0, le=20, max_digits=4, decimal_places=2)


class ConfirmReport(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirmed: Literal[True]
    rows: list[ReviewedGrade] = Field(min_length=1, max_length=200)
    period_type: Literal["annual", "semester"] = "annual"
    academic_year: str | None = Field(default=None, pattern=r"^\d{4}-\d{4}$")
    semester: int | None = Field(default=None, ge=1, le=3)

    @field_validator("academic_year", mode="before")
    @classmethod
    def normalize_year(cls, value):
        if not value:
            return None
        return str(value).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")).strip()

    @model_validator(mode="after")
    def validate_period(self):
        if self.period_type == "semester" and self.semester is None:
            raise ValueError("Semester is required")
        if self.period_type == "annual" and self.semester is not None:
            raise ValueError("Annual reports cannot have a semester")
        return self
