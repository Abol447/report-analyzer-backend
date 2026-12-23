from typing import Annotated
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class InterestAnswer(BaseModel):
    model_config = ConfigDict(extra='forbid')
    question_id: str = Field(pattern=r'^[RIASEC](0[1-9]|10)$')
    value: Annotated[int, Field(strict=True, ge=1, le=5)]


class InterestSubmission(BaseModel):
    model_config = ConfigDict(extra='forbid')
    bank_version: str = Field(min_length=1, max_length=30)
    attempt_id: UUID | None = None
    confirmed: Annotated[bool, Field(strict=True)]
    answers: list[InterestAnswer] = Field(min_length=60, max_length=60)
