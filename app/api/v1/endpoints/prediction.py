from typing import Annotated
from fastapi import APIRouter, Depends, Query, Request, status
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session
from datetime import date
from app.api.dependencies.auth import get_current_active_user
from app.db.session import get_db
from app.models import User
from app.schemas.prediction import (
    PredictionHistoryPageResponse,
    PredictionHistoryResponse,
    PredictionRequest,
    PredictionResponse,
)
from app.services.history_service import get_prediction_history
from app.services.prediction_service import create_prediction

router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"],
)


@router.post(
    "/",
    response_model=PredictionResponse,
    status_code=status.HTTP_200_OK,
)
async def predict(
    payload: PredictionRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(get_current_active_user),
    ],
) -> PredictionResponse:

    model = request.app.state.ml_model

    return create_prediction(
        db=db,
        user=current_user,
        model=model,
        payload=payload,
    )


@router.get(
    "/history",
    response_model=PredictionHistoryPageResponse,
    status_code=status.HTTP_200_OK,
)
def prediction_history(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(get_current_active_user),
    ],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    start_date: date | None = None,
    end_date: date | None = None,
) -> PredictionHistoryPageResponse:

    if start_date and end_date and start_date > end_date:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=422,
            detail="start_date cannot be after end_date.",
        )

    return get_prediction_history(
        db=db,
        user=current_user,
        page=page,
        limit=limit,
        start_date=start_date,
        end_date=end_date,
    )
