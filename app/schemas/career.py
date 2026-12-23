from decimal import Decimal
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Name = Annotated[str, Field(min_length=1, max_length=255)]
Names = Annotated[list[Name], Field(max_length=100)]


def normalized(value):
    return ' '.join(value.translate(str.maketrans('يك', 'یک')).casefold().split())


class CareerCreate(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    confirmed: Literal[True]
    assessment_id: int | None = Field(default=None, gt=0)
    age: int = Field(ge=15, le=90)
    gender: Literal['Male', 'Female', 'Other']
    location: Name
    highest_qualification: Literal['High School', 'Associate', "Bachelor's", "Master's", 'PhD']
    stream: Name
    current_academic_level: Name
    average_value: Decimal = Field(ge=0, max_digits=5, decimal_places=2)
    average_scale: Literal[4, 20, 100]
    technical_skills: Names = Field(min_length=1)
    soft_skills: Names = Field(min_length=1)
    languages: list[Annotated[str, Field(min_length=1, max_length=100)]] = Field(min_length=1, max_length=100)
    certifications: list[Annotated[str, Field(min_length=1, max_length=500)]] = Field(default_factory=list, max_length=100)
    interests: Names = Field(min_length=1)
    gained_skills: Names = Field(default_factory=list)
    preferred_work_style: Literal['Remote', 'Hybrid', 'On-site']
    work_type_interest: Literal['Full-time', 'Part-time', 'Freelance', 'Internship']
    willing_to_relocate: Literal['Yes', 'No', 'Maybe']
    past_jobs_internships: str | None = Field(default=None, max_length=10000)
    achievements: str | None = Field(default=None, max_length=10000)
    target_career_path: Annotated[str, Field(min_length=1, max_length=500)]

    @field_validator('confirmed', mode='before')
    @classmethod
    def explicit_confirmation(cls, value):
        if value is not True:
            raise ValueError('Explicit confirmation required')
        return value

    @field_validator('technical_skills', 'soft_skills', 'languages', 'interests', 'gained_skills')
    @classmethod
    def deduplicate(cls, values):
        result, seen = [], set()
        for value in values:
            key = normalized(value)
            if not key:
                raise ValueError('Empty list item')
            if key not in seen:
                result.append(value)
                seen.add(key)
        return result

    @model_validator(mode='after')
    def valid_average(self):
        if self.average_value > self.average_scale:
            raise ValueError('Average exceeds selected scale')
        return self
