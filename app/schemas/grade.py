from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class GradeCreate(BaseModel):
    raw_subject_name: str = Field(min_length=1, max_length=255)

    subject_name: str = Field(min_length=1, max_length=255)

    score: Decimal = Field(ge=0, le=20, max_digits=4, decimal_places=2)

    credits: int | None = Field(default=None, gt=0)


class GradeResponse(BaseModel):
    id: int
    report_id: int
    raw_subject_name: str
    subject_name: str
    score: Decimal
    credits: int | None

    model_config = ConfigDict(from_attributes=True)


class GradeUpdate(BaseModel):
    subject_name: str | None = Field(default=None, min_length=1, max_length=255)

    score: Decimal | None = Field(
        default=None, ge=0, le=20, max_digits=4, decimal_places=2
    )

    credits: int | None = Field(default=None, gt=0)
