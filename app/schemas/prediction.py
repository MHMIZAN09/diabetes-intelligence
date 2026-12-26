from pydantic import BaseModel, ConfigDict, Field
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pregnancies: int = Field(ge=0, le=20)
    glucose: float = Field(gt=0, le=300)
    blood_pressure: float = Field(gt=0, le=200)
    skin_thickness: float = Field(ge=0, le=100)
    insulin: float = Field(ge=0, le=1000)
    bmi: float = Field(gt=0, le=100)
    diabetes_pedigree_function: float = Field(ge=0, le=3)
    age: int = Field(ge=1, le=120)


class PredictionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prediction: int = Field(ge=0, le=1)
    class_label: str
    probability: float = Field(ge=0, le=1)


class PredictionHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    pregnancies: int
    glucose: float
    blood_pressure: float
    skin_thickness: float
    insulin: float
    bmi: float
    diabetes_pedigree_function: float
    age: int
    prediction: int
    probability: float
    created_at: datetime


class PredictionHistoryPageResponse(BaseModel):
    items: list[PredictionHistoryResponse]
    total: int
    page: int
    limit: int
    total_pages: int
