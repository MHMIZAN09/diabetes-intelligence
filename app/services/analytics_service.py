from datetime import date, datetime, timedelta

from sqlalchemy import Date, case, cast, func, select
from sqlalchemy.orm import Session

from app.models import Prediction, User
from app.schemas.analytics import (
    AgeWisePredictionItemResponse,
    AgeWisePredictionResponse,
    BMIAnalyticsResponse,
    BMICategoryItemResponse,
    BMIHistoryItemResponse,
    GlucoseAnalyticsResponse,
    GlucoseHistoryItemResponse,
    HealthFeatureItemResponse,
    HealthFeatureSummaryResponse,
    HealthMetricHistoryResponse,
    HealthMetricItemResponse,
    MonthlyComparisonPeriodResponse,
    MonthlyComparisonResponse,
    PredictionCalendarItemResponse,
    PredictionCalendarResponse,
    PredictionSummaryResponse,
    PredictionTrendItemResponse,
    PredictionTrendResponse,
    ProbabilityDistributionItemResponse,
    ProbabilityDistributionResponse,
    RiskDistributionItemResponse,
    RiskDistributionResponse,
)

# =========================================================
# Shared Helpers
# =========================================================


def _prediction_counts(db: Session, user: User, start_date: date, end_date: date):
    """Get prediction counts for an inclusive date range."""

    prediction_date = cast(Prediction.created_at, Date)

    statement = select(
        func.count(Prediction.id).label("total"),
        func.sum(case((Prediction.prediction == 1, 1), else_=0)).label("diabetic"),
        func.sum(case((Prediction.prediction == 0, 1), else_=0)).label("non_diabetic"),
    ).where(
        Prediction.user_id == user.id,
        prediction_date >= start_date,
        prediction_date <= end_date,
    )

    row = db.execute(statement).one()

    return {
        "total": row.total or 0,
        "diabetic": row.diabetic or 0,
        "non_diabetic": row.non_diabetic or 0,
    }


def _get_month_period(
    db: Session,
    user: User,
    month_start: date,
    month_end: date,
) -> MonthlyComparisonPeriodResponse:
    counts = _prediction_counts(
        db=db,
        user=user,
        start_date=month_start,
        end_date=month_end,
    )

    return MonthlyComparisonPeriodResponse(
        month=month_start.strftime("%B %Y"),
        total_predictions=counts["total"],
        diabetic_predictions=counts["diabetic"],
        non_diabetic_predictions=counts["non_diabetic"],
    )


# =========================================================
# 1. Prediction Summary
# =========================================================


def get_prediction_summary(
    db: Session,
    user: User,
) -> PredictionSummaryResponse:

    statement = select(
        func.count(Prediction.id).label("total"),
        func.sum(case((Prediction.prediction == 1, 1), else_=0)).label("diabetic"),
        func.sum(case((Prediction.prediction == 0, 1), else_=0)).label("non_diabetic"),
        func.avg(Prediction.probability).label("average_probability"),
    ).where(Prediction.user_id == user.id)

    result = db.execute(statement).one()

    total = result.total or 0
    diabetic = result.diabetic or 0
    non_diabetic = result.non_diabetic or 0
    average_probability = result.average_probability or 0

    return PredictionSummaryResponse(
        total_predictions=total,
        diabetic_predictions=diabetic,
        non_diabetic_predictions=non_diabetic,
        diabetic_percentage=round(diabetic / total * 100 if total else 0, 2),
        non_diabetic_percentage=round(non_diabetic / total * 100 if total else 0, 2),
        average_probability=round(float(average_probability), 5),
    )


# =========================================================
# 2. Prediction Trends
# =========================================================


def get_prediction_trends(
    db: Session,
    user: User,
    days: int = 30,
) -> PredictionTrendResponse:

    today = date.today()
    start_date = today - timedelta(days=days - 1)
    prediction_date = cast(Prediction.created_at, Date)

    statement = (
        select(
            prediction_date.label("prediction_date"),
            func.count(Prediction.id).label("total"),
            func.sum(case((Prediction.prediction == 1, 1), else_=0)).label("diabetic"),
            func.sum(case((Prediction.prediction == 0, 1), else_=0)).label(
                "non_diabetic"
            ),
        )
        .where(
            Prediction.user_id == user.id,
            prediction_date >= start_date,
            prediction_date <= today,
        )
        .group_by(prediction_date)
        .order_by(prediction_date.asc())
    )

    results = db.execute(statement).all()

    trends = [
        PredictionTrendItemResponse(
            date=row.prediction_date,
            total_predictions=row.total,
            diabetic_predictions=row.diabetic or 0,
            non_diabetic_predictions=row.non_diabetic or 0,
        )
        for row in results
    ]

    return PredictionTrendResponse(
        days=days,
        trends=trends,
    )


# =========================================================
# 3. Health Metric History
# =========================================================


def get_health_metric_history(
    db: Session,
    user: User,
) -> HealthMetricHistoryResponse:

    statement = (
        select(
            Prediction.created_at,
            Prediction.glucose,
            Prediction.bmi,
        )
        .where(Prediction.user_id == user.id)
        .order_by(
            Prediction.created_at.asc(),
            Prediction.id.asc(),
        )
    )

    results = db.execute(statement).all()

    records = [
        HealthMetricItemResponse(
            date=row.created_at,
            glucose=float(row.glucose),
            bmi=float(row.bmi),
        )
        for row in results
    ]

    return HealthMetricHistoryResponse(
        total_records=len(records),
        records=records,
    )


# =========================================================
# 4. Age-wise Predictions
# =========================================================


def get_age_wise_predictions(
    db: Session,
    user: User,
) -> AgeWisePredictionResponse:

    age_group = case(
        (Prediction.age <= 20, "1-20"),
        (Prediction.age <= 30, "21-30"),
        (Prediction.age <= 40, "31-40"),
        (Prediction.age <= 50, "41-50"),
        (Prediction.age <= 60, "51-60"),
        else_="61+",
    )

    age_order = case(
        (Prediction.age <= 20, 1),
        (Prediction.age <= 30, 2),
        (Prediction.age <= 40, 3),
        (Prediction.age <= 50, 4),
        (Prediction.age <= 60, 5),
        else_=6,
    )

    statement = (
        select(
            age_group.label("age_group"),
            func.count(Prediction.id).label("total"),
            func.sum(case((Prediction.prediction == 1, 1), else_=0)).label("diabetic"),
            func.sum(case((Prediction.prediction == 0, 1), else_=0)).label(
                "non_diabetic"
            ),
        )
        .where(Prediction.user_id == user.id)
        .group_by(age_group, age_order)
        .order_by(age_order)
    )

    results = db.execute(statement).all()

    age_groups = [
        AgeWisePredictionItemResponse(
            age_group=row.age_group,
            total_predictions=row.total,
            diabetic_predictions=row.diabetic or 0,
            non_diabetic_predictions=row.non_diabetic or 0,
        )
        for row in results
    ]

    return AgeWisePredictionResponse(
        total_records=sum(item.total_predictions for item in age_groups),
        age_groups=age_groups,
    )


# =========================================================
# 5. Probability Distribution
# =========================================================


def get_probability_distribution(
    db: Session,
    user: User,
) -> ProbabilityDistributionResponse:

    probability_range = case(
        (Prediction.probability < 0.20, "0-20%"),
        (Prediction.probability < 0.40, "20-40%"),
        (Prediction.probability < 0.60, "40-60%"),
        (Prediction.probability < 0.80, "60-80%"),
        else_="80-100%",
    )

    range_order = case(
        (Prediction.probability < 0.20, 1),
        (Prediction.probability < 0.40, 2),
        (Prediction.probability < 0.60, 3),
        (Prediction.probability < 0.80, 4),
        else_=5,
    )

    statement = (
        select(
            probability_range.label("probability_range"),
            func.count(Prediction.id).label("total"),
            func.sum(case((Prediction.prediction == 1, 1), else_=0)).label("diabetic"),
            func.sum(case((Prediction.prediction == 0, 1), else_=0)).label(
                "non_diabetic"
            ),
        )
        .where(Prediction.user_id == user.id)
        .group_by(probability_range, range_order)
        .order_by(range_order)
    )

    results = db.execute(statement).all()

    distribution = [
        ProbabilityDistributionItemResponse(
            probability_range=row.probability_range,
            total_predictions=row.total,
            diabetic_predictions=row.diabetic or 0,
            non_diabetic_predictions=row.non_diabetic or 0,
        )
        for row in results
    ]

    return ProbabilityDistributionResponse(
        total_records=sum(item.total_predictions for item in distribution),
        distribution=distribution,
    )


# =========================================================
# 6. Risk Distribution
# =========================================================


def get_risk_distribution(
    db: Session,
    user: User,
) -> RiskDistributionResponse:

    risk_level = case(
        (Prediction.probability < 0.40, "Low"),
        (Prediction.probability < 0.70, "Moderate"),
        else_="High",
    )

    risk_order = case(
        (Prediction.probability < 0.40, 1),
        (Prediction.probability < 0.70, 2),
        else_=3,
    )

    statement = (
        select(
            risk_level.label("risk_level"),
            func.count(Prediction.id).label("total"),
        )
        .where(Prediction.user_id == user.id)
        .group_by(risk_level, risk_order)
        .order_by(risk_order)
    )

    results = db.execute(statement).all()
    total = sum(row.total for row in results)

    distribution = [
        RiskDistributionItemResponse(
            risk_level=row.risk_level,
            total_predictions=row.total,
            percentage=round(row.total / total * 100 if total else 0, 2),
        )
        for row in results
    ]

    return RiskDistributionResponse(
        total_records=total,
        distribution=distribution,
    )


# =========================================================
# 7. Glucose Analytics
# =========================================================


def get_glucose_analytics(
    db: Session,
    user: User,
    days: int = 90,
) -> GlucoseAnalyticsResponse:

    today = date.today()
    start_date = today - timedelta(days=days - 1)
    prediction_date = cast(Prediction.created_at, Date)

    statement = select(
        func.count(Prediction.id).label("total"),
        func.avg(Prediction.glucose).label("average"),
        func.min(Prediction.glucose).label("minimum"),
        func.max(Prediction.glucose).label("maximum"),
    ).where(
        Prediction.user_id == user.id,
        prediction_date >= start_date,
        prediction_date <= today,
    )

    summary = db.execute(statement).one()

    history_statement = (
        select(Prediction.created_at, Prediction.glucose)
        .where(
            Prediction.user_id == user.id,
            prediction_date >= start_date,
            prediction_date <= today,
        )
        .order_by(Prediction.created_at.asc())
    )

    results = db.execute(history_statement).all()

    records = [
        GlucoseHistoryItemResponse(
            date=row.created_at,
            glucose=float(row.glucose),
        )
        for row in results
    ]

    return GlucoseAnalyticsResponse(
        total_records=summary.total or 0,
        average_glucose=round(float(summary.average or 0), 2),
        minimum_glucose=float(summary.minimum or 0),
        maximum_glucose=float(summary.maximum or 0),
        records=records,
    )


# =========================================================
# 8. BMI Analytics
# =========================================================


def get_bmi_analytics(
    db: Session,
    user: User,
    days: int = 90,
) -> BMIAnalyticsResponse:

    today = date.today()
    start_date = today - timedelta(days=days - 1)
    prediction_date = cast(Prediction.created_at, Date)

    statement = select(
        func.count(Prediction.id).label("total"),
        func.avg(Prediction.bmi).label("average"),
        func.min(Prediction.bmi).label("minimum"),
        func.max(Prediction.bmi).label("maximum"),
    ).where(
        Prediction.user_id == user.id,
        prediction_date >= start_date,
        prediction_date <= today,
    )

    summary = db.execute(statement).one()

    bmi_category = case(
        (Prediction.bmi < 18.5, "Underweight"),
        (Prediction.bmi < 25, "Normal"),
        (Prediction.bmi < 30, "Overweight"),
        else_="Obese",
    )

    category_order = case(
        (Prediction.bmi < 18.5, 1),
        (Prediction.bmi < 25, 2),
        (Prediction.bmi < 30, 3),
        else_=4,
    )

    category_statement = (
        select(
            bmi_category.label("category"),
            func.count(Prediction.id).label("total"),
        )
        .where(
            Prediction.user_id == user.id,
            prediction_date >= start_date,
            prediction_date <= today,
        )
        .group_by(bmi_category, category_order)
        .order_by(category_order)
    )

    category_results = db.execute(category_statement).all()
    total = summary.total or 0

    categories = [
        BMICategoryItemResponse(
            category=row.category,
            total_records=row.total,
            percentage=round(row.total / total * 100 if total else 0, 2),
        )
        for row in category_results
    ]

    history_statement = (
        select(Prediction.created_at, Prediction.bmi)
        .where(
            Prediction.user_id == user.id,
            prediction_date >= start_date,
            prediction_date <= today,
        )
        .order_by(Prediction.created_at.asc())
    )

    history_results = db.execute(history_statement).all()

    records = [
        BMIHistoryItemResponse(
            date=row.created_at,
            bmi=float(row.bmi),
        )
        for row in history_results
    ]

    return BMIAnalyticsResponse(
        total_records=total,
        average_bmi=round(float(summary.average or 0), 2),
        minimum_bmi=float(summary.minimum or 0),
        maximum_bmi=float(summary.maximum or 0),
        categories=categories,
        records=records,
    )


# =========================================================
# 9. Monthly Comparison
# =========================================================


def get_monthly_comparison(
    db: Session,
    user: User,
) -> MonthlyComparisonResponse:

    today = date.today()

    current_start = today.replace(day=1)

    if current_start.month == 1:
        previous_start = date(current_start.year - 1, 12, 1)
    else:
        previous_start = date(
            current_start.year,
            current_start.month - 1,
            1,
        )

    previous_end = current_start - timedelta(days=1)

    current_period = _get_month_period(
        db=db,
        user=user,
        month_start=current_start,
        month_end=today,
    )

    previous_period = _get_month_period(
        db=db,
        user=user,
        month_start=previous_start,
        month_end=previous_end,
    )

    change = current_period.total_predictions - previous_period.total_predictions

    previous_total = previous_period.total_predictions

    change_percentage = (
        change / previous_total * 100
        if previous_total
        else (100.0 if change > 0 else 0.0)
    )

    return MonthlyComparisonResponse(
        current_month=current_period,
        previous_month=previous_period,
        prediction_change=change,
        prediction_change_percentage=round(change_percentage, 2),
    )


# =========================================================
# 10. Prediction Calendar
# =========================================================


def get_prediction_calendar(
    db: Session,
    user: User,
    days: int = 30,
) -> PredictionCalendarResponse:

    today = date.today()
    start_date = today - timedelta(days=days - 1)
    prediction_date = cast(Prediction.created_at, Date)

    statement = (
        select(
            prediction_date.label("date"),
            func.count(Prediction.id).label("total"),
            func.sum(case((Prediction.prediction == 1, 1), else_=0)).label("diabetic"),
            func.sum(case((Prediction.prediction == 0, 1), else_=0)).label(
                "non_diabetic"
            ),
        )
        .where(
            Prediction.user_id == user.id,
            prediction_date >= start_date,
            prediction_date <= today,
        )
        .group_by(prediction_date)
        .order_by(prediction_date.asc())
    )

    results = db.execute(statement).all()

    daily_data = {row.date: row for row in results}

    calendar = []

    for offset in range(days):
        current_date = start_date + timedelta(days=offset)
        row = daily_data.get(current_date)

        calendar.append(
            PredictionCalendarItemResponse(
                date=current_date,
                total_predictions=row.total if row else 0,
                diabetic_predictions=(row.diabetic or 0 if row else 0),
                non_diabetic_predictions=(row.non_diabetic or 0 if row else 0),
            )
        )

    return PredictionCalendarResponse(
        days=days,
        total_records=sum(item.total_predictions for item in calendar),
        calendar=calendar,
    )


# =========================================================
# 11. Health Feature Summary
# =========================================================


def get_health_feature_summary(
    db: Session,
    user: User,
) -> HealthFeatureSummaryResponse:

    feature_columns = [
        ("pregnancies", Prediction.pregnancies),
        ("glucose", Prediction.glucose),
        ("blood_pressure", Prediction.blood_pressure),
        ("skin_thickness", Prediction.skin_thickness),
        ("insulin", Prediction.insulin),
        ("bmi", Prediction.bmi),
        (
            "diabetes_pedigree_function",
            Prediction.diabetes_pedigree_function,
        ),
        ("age", Prediction.age),
    ]

    expressions = [func.count(Prediction.id).label("total")]

    for name, column in feature_columns:
        expressions.extend(
            [
                func.avg(column).label(f"{name}_average"),
                func.min(column).label(f"{name}_minimum"),
                func.max(column).label(f"{name}_maximum"),
            ]
        )

    statement = select(*expressions).where(Prediction.user_id == user.id)

    result = db.execute(statement).one()
    total = result.total or 0

    features = []

    for name, _column in feature_columns:
        features.append(
            HealthFeatureItemResponse(
                feature=name,
                average=round(float(getattr(result, f"{name}_average") or 0), 2),
                minimum=float(getattr(result, f"{name}_minimum") or 0),
                maximum=float(getattr(result, f"{name}_maximum") or 0),
            )
        )

    return HealthFeatureSummaryResponse(
        total_records=total,
        features=features,
    )
