from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class PredictionSummaryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)
    diabetic_percentage: float = Field(ge=0, le=100)
    non_diabetic_percentage: float = Field(ge=0, le=100)
    average_probability: float = Field(ge=0, le=1)


class PredictionTrendItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)


class PredictionTrendResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    days: int
    trends: list[PredictionTrendItemResponse]


class HealthMetricItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: datetime
    glucose: float = Field(ge=0)
    bmi: float = Field(ge=0)


class HealthMetricHistoryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_records: int = Field(ge=0)
    records: list[HealthMetricItemResponse]


class AgeWisePredictionItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    age_group: str
    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)


class AgeWisePredictionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_records: int = Field(ge=0)
    age_groups: list[AgeWisePredictionItemResponse]


class ProbabilityDistributionItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    probability_range: str
    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)


class ProbabilityDistributionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_records: int = Field(ge=0)
    distribution: list[ProbabilityDistributionItemResponse]


class RiskDistributionItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    risk_level: str
    total_predictions: int = Field(ge=0)
    percentage: float = Field(ge=0, le=100)


class RiskDistributionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_records: int = Field(ge=0)
    distribution: list[RiskDistributionItemResponse]


class GlucoseHistoryItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: datetime
    glucose: float = Field(ge=0)


class GlucoseAnalyticsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_records: int = Field(ge=0)
    average_glucose: float = Field(ge=0)
    minimum_glucose: float = Field(ge=0)
    maximum_glucose: float = Field(ge=0)
    records: list[GlucoseHistoryItemResponse]


class BMICategoryItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: str
    total_records: int = Field(ge=0)
    percentage: float = Field(ge=0, le=100)


class BMIHistoryItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: datetime
    bmi: float = Field(ge=0)


class BMIAnalyticsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_records: int = Field(ge=0)
    average_bmi: float = Field(ge=0)
    minimum_bmi: float = Field(ge=0)
    maximum_bmi: float = Field(ge=0)
    categories: list[BMICategoryItemResponse]
    records: list[BMIHistoryItemResponse]


class MonthlyComparisonPeriodResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    month: str
    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)


class MonthlyComparisonResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    current_month: MonthlyComparisonPeriodResponse
    previous_month: MonthlyComparisonPeriodResponse
    prediction_change: int
    prediction_change_percentage: float


class PredictionCalendarItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
    total_predictions: int = Field(ge=0)
    diabetic_predictions: int = Field(ge=0)
    non_diabetic_predictions: int = Field(ge=0)


class PredictionCalendarResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    days: int
    total_records: int = Field(ge=0)
    calendar: list[PredictionCalendarItemResponse]


class HealthFeatureItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    feature: str
    average: float = Field(ge=0)
    minimum: float = Field(ge=0)
    maximum: float = Field(ge=0)


class HealthFeatureSummaryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_records: int = Field(ge=0)
    features: list[HealthFeatureItemResponse]
