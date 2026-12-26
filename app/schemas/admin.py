import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


class AdminDashboardSummaryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_users: int = Field(ge=0)
    active_users: int = Field(ge=0)
    inactive_users: int = Field(ge=0)
    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)
    diabetic_percentage: float = Field(ge=0, le=100)
    non_diabetic_percentage: float = Field(ge=0, le=100)


class AdminTrendItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)


class AdminTrendResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    days: int
    trends: list[AdminTrendItemResponse]


class AdminModelMetricsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_name: str
    version: str
    algorithm: str
    metrics: dict[str, float | int | str]
    is_active: bool
    created_at: datetime


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime
    total_predictions: int = 0


class AdminUserListResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[AdminUserResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class AdminUserDetailResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user: AdminUserResponse
    total_predictions: int
    diabetic_predictions: int
    non_diabetic_predictions: int
    average_probability: float = Field(ge=0, le=1)


class AdminUserStatusUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_active: bool


class AdminUserStatusUpdateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID
    email: EmailStr
    is_active: bool
    message: str
