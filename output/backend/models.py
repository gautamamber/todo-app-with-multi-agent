from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, Literal
from datetime import datetime, timezone
from enum import Enum


class PriorityEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class StatusEnum(str, Enum):
    all = "all"
    active = "active"
    completed = "completed"


class PriorityFilterEnum(str, Enum):
    all = "all"
    low = "low"
    medium = "medium"
    high = "high"


# ──────────────────────────────────────────────
# Request Models
# ──────────────────────────────────────────────

class TodoCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=150, description="Title of the todo")
    description: Optional[str] = Field(default="", max_length=1000, description="Optional description")
    priority: PriorityEnum = Field(..., description="Priority level: low, medium, or high")
    due_date: Optional[str] = Field(default=None, description="Optional due date in YYYY-MM-DD format")

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty or whitespace.")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def default_description(cls, v):
        if v is None:
            return ""
        return v

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("due_date must be in YYYY-MM-DD format.")
        return v


class TodoUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    description: Optional[str] = Field(default=None, max_length=1000)
    priority: Optional[PriorityEnum] = Field(default=None)
    due_date: Optional[str] = Field(default=None, description="YYYY-MM-DD or null to clear")

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty or whitespace.")
        return v

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("due_date must be in YYYY-MM-DD format.")
        return v

    @model_validator(mode="after")
    def at_least_one_field(self) -> "TodoUpdateRequest":
        if all(
            getattr(self, field) is None
            for field in ["title", "description", "priority", "due_date"]
        ):
            raise ValueError("At least one field must be provided for update.")
        return self


# ──────────────────────────────────────────────
# Response Models
# ──────────────────────────────────────────────

class TodoResponse(BaseModel):
    id: str = Field(..., description="UUID string identifier")
    title: str
    description: str
    priority: PriorityEnum
    due_date: Optional[str] = None
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"populate_by_name": True}


class TodoListResponse(BaseModel):
    todos: list[TodoResponse]
    count: int


class SummaryResponse(BaseModel):
    total: int
    active: int
    completed: int


class HealthResponse(BaseModel):
    status: str
    message: str