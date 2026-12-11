from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class FeedbackCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    employee_name: str = Field(min_length=1, max_length=100)
    department: str = Field(min_length=1, max_length=100)
    feedback_category: str = Field(min_length=1, max_length=50)
    rating: int = Field(ge=1, le=5)
    comments: str = Field(min_length=1, max_length=500)


class FeedbackUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    rating: Optional[int] = Field(default=None, ge=1, le=5)
    comments: Optional[str] = Field(default=None, min_length=1, max_length=500)


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    feedback_id: int
    employee_name: str
    department: str
    feedback_category: str
    rating: int
    comments: str
