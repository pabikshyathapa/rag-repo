
from datetime import date, time

from pydantic import BaseModel, EmailStr, Field, field_validator


class BookingCreate(BaseModel):
    name: str = Field(..., min_length=2)
    email: EmailStr
    interview_date: date
    interview_time: time

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return value.strip()

    @field_validator("interview_date")
    @classmethod
    def validate_interview_date(cls, value: date) -> date:
        if value < date.today():
            raise ValueError("Interview date cannot be in the past.")
        return value


class BookingResponse(BaseModel):
    id: int
    name: str
    email: str
    interview_date: date
    interview_time: time

    model_config = {"from_attributes": True}
