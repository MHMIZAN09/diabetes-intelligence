from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies.admin import get_current_admin
from app.db.session import get_db
from app.models import User, UserRole
from app.schemas.admin import (
    AdminDashboardSummaryResponse,
    AdminModelMetricsResponse,
    AdminTrendResponse,
    AdminUserDetailResponse,
    AdminUserListResponse,
    AdminUserStatusUpdateRequest,
    AdminUserStatusUpdateResponse,
)
from app.services.admin_service import (
    get_active_model_metrics,
    get_admin_dashboard_summary,
    get_admin_prediction_trends,
    get_admin_user_detail,
    get_admin_users,
    update_admin_user_status,
)

router = APIRouter(
    prefix="/admin",
    tags=["Admin Dashboard"],
)

DatabaseSession = Annotated[Session, Depends(get_db)]
CurrentAdmin = Annotated[User, Depends(get_current_admin)]


@router.get(
    "/dashboard/summary",
    response_model=AdminDashboardSummaryResponse,
)
def dashboard_summary(
    db: DatabaseSession,
    admin: CurrentAdmin,
) -> AdminDashboardSummaryResponse:

    return get_admin_dashboard_summary(db=db)


@router.get(
    "/dashboard/trends",
    response_model=AdminTrendResponse,
)
def dashboard_trends(
    db: DatabaseSession,
    admin: CurrentAdmin,
    days: Annotated[int, Query(ge=7, le=365)] = 30,
) -> AdminTrendResponse:

    return get_admin_prediction_trends(
        db=db,
        days=days,
    )


@router.get(
    "/dashboard/model-metrics",
    response_model=AdminModelMetricsResponse,
)
def dashboard_model_metrics(
    db: DatabaseSession,
    admin: CurrentAdmin,
) -> AdminModelMetricsResponse:

    result = get_active_model_metrics(db=db)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active ML model found.",
        )

    return result


@router.get(
    "/users",
    response_model=AdminUserListResponse,
)
def list_users(
    db: DatabaseSession,
    admin: CurrentAdmin,
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    search: Annotated[str | None, Query(max_length=255)] = None,
    role: UserRole | None = None,
    is_active: bool | None = None,
) -> AdminUserListResponse:

    return get_admin_users(
        db=db,
        page=page,
        limit=limit,
        search=search,
        role=role,
        is_active=is_active,
    )


@router.get(
    "/users/{user_id}",
    response_model=AdminUserDetailResponse,
)
def user_detail(
    user_id: UUID,
    db: DatabaseSession,
    admin: CurrentAdmin,
) -> AdminUserDetailResponse:

    try:
        return get_admin_user_detail(
            db=db,
            user_id=user_id,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.patch(
    "/users/{user_id}/status",
    response_model=AdminUserStatusUpdateResponse,
)
def update_user_status(
    user_id: UUID,
    payload: AdminUserStatusUpdateRequest,
    db: DatabaseSession,
    admin: CurrentAdmin,
) -> AdminUserStatusUpdateResponse:

    try:
        return update_admin_user_status(
            db=db,
            user_id=user_id,
            is_active=payload.is_active,
            current_admin=admin,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
