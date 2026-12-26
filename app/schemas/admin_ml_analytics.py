from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class MLAnalyticsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_name: str
    version: str
    algorithm: str
    data: Any


class MLModelInfoResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_name: str
    version: str
    algorithm: str
    is_active: bool
    created_at: datetime
