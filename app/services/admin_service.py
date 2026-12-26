import math
from datetime import date, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import Date, case, cast, func, or_, select
from sqlalchemy.orm import Session

from app.models import ModelVersion, Prediction, User, UserRole
from app.schemas.admin import (
    AdminDashboardSummaryResponse,
    AdminModelMetricsResponse,
    AdminTrendItemResponse,
    AdminTrendResponse,
    AdminUserDetailResponse,
    AdminUserListResponse,
    AdminUserResponse,
    AdminUserStatusUpdateResponse,
)


def get_admin_dashboard_summary(
    db: Session,
) -> AdminDashboardSummaryResponse:

    total_users = db.scalar(select(func.count(User.id))) or 0

    active_users = (
        db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0
    )

    total, diabetic, non_diabetic = db.execute(
        select(
            func.count(Prediction.id),
            func.sum(case((Prediction.prediction == 1, 1), else_=0)),
            func.sum(case((Prediction.prediction == 0, 1), else_=0)),
        )
    ).one()

    total = total or 0
    diabetic = diabetic or 0
    non_diabetic = non_diabetic or 0

    return AdminDashboardSummaryResponse(
        total_users=total_users,
        active_users=active_users,
        inactive_users=total_users - active_users,
        total_predictions=total,
        diabetic_predictions=diabetic,
        non_diabetic_predictions=non_diabetic,
        diabetic_percentage=round(diabetic / total * 100 if total else 0, 2),
        non_diabetic_percentage=round(non_diabetic / total * 100 if total else 0, 2),
    )


def get_admin_prediction_trends(
    db: Session,
    days: int = 30,
) -> AdminTrendResponse:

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
            prediction_date >= start_date,
            prediction_date <= today,
        )
        .group_by(prediction_date)
        .order_by(prediction_date.asc())
    )

    results = db.execute(statement).all()

    trends = [
        AdminTrendItemResponse(
            date=row.prediction_date,
            total_predictions=row.total,
            diabetic_predictions=row.diabetic or 0,
            non_diabetic_predictions=row.non_diabetic or 0,
        )
        for row in results
    ]

    return AdminTrendResponse(
        days=days,
        trends=trends,
    )


def get_active_model_metrics(
    db: Session,
) -> AdminModelMetricsResponse | None:

    model = db.scalar(
        select(ModelVersion)
        .where(ModelVersion.is_active.is_(True))
        .order_by(ModelVersion.created_at.desc())
        .limit(1)
    )

    if model is None:
        return None

    metrics: dict[str, Any] = model.metrics or {}

    return AdminModelMetricsResponse(
        model_name=model.model_name,
        version=model.version,
        algorithm=model.algorithm,
        metrics=metrics,
        is_active=model.is_active,
        created_at=model.created_at,
    )


def get_admin_users(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str | None = None,
    role: UserRole | None = None,
    is_active: bool | None = None,
) -> AdminUserListResponse:

    filters = []

    if search:
        search_term = f"%{search.strip()}%"
        filters.append(
            or_(
                User.full_name.ilike(search_term),
                User.email.ilike(search_term),
            )
        )

    if role is not None:
        filters.append(User.role == role)

    if is_active is not None:
        filters.append(User.is_active.is_(is_active))

    total = db.scalar(select(func.count(User.id)).where(*filters)) or 0

    prediction_count = (
        select(func.count(Prediction.id))
        .where(Prediction.user_id == User.id)
        .correlate(User)
        .scalar_subquery()
    )

    statement = (
        select(
            User,
            prediction_count.label("total_predictions"),
        )
        .where(*filters)
        .order_by(User.created_at.desc(), User.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    )

    results = db.execute(statement).all()

    items = [
        AdminUserResponse(
            id=row.User.id,
            full_name=row.User.full_name,
            email=row.User.email,
            role=row.User.role,
            is_active=row.User.is_active,
            created_at=row.User.created_at,
            updated_at=row.User.updated_at,
            total_predictions=row.total_predictions,
        )
        for row in results
    ]

    return AdminUserListResponse(
        items=items,
        total=total,
        page=page,
        limit=limit,
        total_pages=math.ceil(total / limit) if total else 0,
    )


def get_admin_user_detail(
    db: Session,
    user_id: UUID,
) -> AdminUserDetailResponse:

    user = db.get(User, user_id)

    if user is None:
        raise ValueError("User not found.")

    total, diabetic, non_diabetic, average_probability = db.execute(
        select(
            func.count(Prediction.id),
            func.sum(case((Prediction.prediction == 1, 1), else_=0)),
            func.sum(case((Prediction.prediction == 0, 1), else_=0)),
            func.avg(Prediction.probability),
        ).where(Prediction.user_id == user_id)
    ).one()

    return AdminUserDetailResponse(
        user=AdminUserResponse(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
            total_predictions=total or 0,
        ),
        total_predictions=total or 0,
        diabetic_predictions=diabetic or 0,
        non_diabetic_predictions=non_diabetic or 0,
        average_probability=round(float(average_probability or 0), 5),
    )


def update_admin_user_status(
    db: Session,
    user_id: UUID,
    is_active: bool,
    current_admin: User,
) -> AdminUserStatusUpdateResponse:

    user = db.get(User, user_id)

    if user is None:
        raise ValueError("User not found.")

    if user.id == current_admin.id and not is_active:
        raise ValueError("You cannot deactivate your own account.")

    user.is_active = is_active

    try:
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise

    return AdminUserStatusUpdateResponse(
        id=user.id,
        email=user.email,
        is_active=user.is_active,
        message=(
            "User account activated." if is_active else "User account deactivated."
        ),
    )
