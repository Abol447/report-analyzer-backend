from datetime import datetime
from typing import Literal, Any

from pydantic import BaseModel, ConfigDict, Field

AnalysisTypeSchema = Literal[
    "average",
    "best_worst",
    "trend",
]


class AnalysisCreate(BaseModel):
    report_id: int | None = Field(default=None, gt=0)

    analysis_type: AnalysisTypeSchema

    results: dict[str, Any]


class AnalysisResponse(BaseModel):
    id: int
    user_id: int
    report_id: int | None
    analysis_type: AnalysisTypeSchema
    results: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
