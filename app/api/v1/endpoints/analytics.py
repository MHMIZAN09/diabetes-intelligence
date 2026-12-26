from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_active_user
from app.db.session import get_db
from app.models import User

from app.schemas.analytics import (
    AgeWisePredictionResponse,
    BMIAnalyticsResponse,
    GlucoseAnalyticsResponse,
    HealthFeatureSummaryResponse,
    HealthMetricHistoryResponse,
    MonthlyComparisonResponse,
    PredictionCalendarResponse,
    PredictionSummaryResponse,
    PredictionTrendResponse,
    ProbabilityDistributionResponse,
    RiskDistributionResponse,
)

from app.services.analytics_service import (
    get_age_wise_predictions,
    get_bmi_analytics,
    get_glucose_analytics,
    get_health_feature_summary,
    get_health_metric_history,
    get_monthly_comparison,
    get_prediction_calendar,
    get_prediction_summary,
    get_prediction_trends,
    get_probability_distribution,
    get_risk_distribution,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


DatabaseSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_active_user)]


@router.get(
    "/summary",
    response_model=PredictionSummaryResponse,
    status_code=status.HTTP_200_OK,
)
def prediction_summary(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> PredictionSummaryResponse:

    return get_prediction_summary(
        db=db,
        user=current_user,
    )


@router.get(
    "/trends",
    response_model=PredictionTrendResponse,
    status_code=status.HTTP_200_OK,
)
def prediction_trends(
    db: DatabaseSession,
    current_user: CurrentUser,
    days: Annotated[int, Query(ge=7, le=365)] = 30,
) -> PredictionTrendResponse:

    return get_prediction_trends(
        db=db,
        user=current_user,
        days=days,
    )


@router.get(
    "/health-metrics",
    response_model=HealthMetricHistoryResponse,
    status_code=status.HTTP_200_OK,
)
def health_metric_history(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> HealthMetricHistoryResponse:

    return get_health_metric_history(
        db=db,
        user=current_user,
    )


@router.get(
    "/age-distribution",
    response_model=AgeWisePredictionResponse,
    status_code=status.HTTP_200_OK,
)
def age_wise_predictions(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> AgeWisePredictionResponse:

    return get_age_wise_predictions(
        db=db,
        user=current_user,
    )


@router.get(
    "/probability-distribution",
    response_model=ProbabilityDistributionResponse,
    status_code=status.HTTP_200_OK,
)
def probability_distribution(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> ProbabilityDistributionResponse:

    return get_probability_distribution(
        db=db,
        user=current_user,
    )


@router.get(
    "/risk-distribution",
    response_model=RiskDistributionResponse,
    status_code=status.HTTP_200_OK,
)
def risk_distribution(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> RiskDistributionResponse:

    return get_risk_distribution(
        db=db,
        user=current_user,
    )


@router.get(
    "/glucose",
    response_model=GlucoseAnalyticsResponse,
    status_code=status.HTTP_200_OK,
)
def glucose_analytics(
    db: DatabaseSession,
    current_user: CurrentUser,
    days: Annotated[int, Query(ge=7, le=365)] = 90,
) -> GlucoseAnalyticsResponse:

    return get_glucose_analytics(
        db=db,
        user=current_user,
        days=days,
    )


@router.get(
    "/bmi",
    response_model=BMIAnalyticsResponse,
    status_code=status.HTTP_200_OK,
)
def bmi_analytics(
    db: DatabaseSession,
    current_user: CurrentUser,
    days: Annotated[int, Query(ge=7, le=365)] = 90,
) -> BMIAnalyticsResponse:

    return get_bmi_analytics(
        db=db,
        user=current_user,
        days=days,
    )


@router.get(
    "/monthly-comparison",
    response_model=MonthlyComparisonResponse,
    status_code=status.HTTP_200_OK,
)
def monthly_comparison(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> MonthlyComparisonResponse:

    return get_monthly_comparison(
        db=db,
        user=current_user,
    )


@router.get(
    "/calendar",
    response_model=PredictionCalendarResponse,
    status_code=status.HTTP_200_OK,
)
def prediction_calendar(
    db: DatabaseSession,
    current_user: CurrentUser,
    days: Annotated[int, Query(ge=7, le=365)] = 30,
) -> PredictionCalendarResponse:

    return get_prediction_calendar(
        db=db,
        user=current_user,
        days=days,
    )


@router.get(
    "/feature-summary",
    response_model=HealthFeatureSummaryResponse,
    status_code=status.HTTP_200_OK,
)
def health_feature_summary(
    db: DatabaseSession,
    current_user: CurrentUser,
) -> HealthFeatureSummaryResponse:

    return get_health_feature_summary(
        db=db,
        user=current_user,
    )
