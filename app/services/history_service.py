from datetime import date, datetime, time, timedelta, timezone
import math

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Prediction, User
from app.schemas.prediction import (
    PredictionHistoryPageResponse,
    PredictionHistoryResponse,
)


def get_prediction_history(
    db: Session,
    user: User,
    page: int = 1,
    limit: int = 10,
    start_date: date | None = None,
    end_date: date | None = None,
) -> PredictionHistoryPageResponse:

    filters = [Prediction.user_id == user.id]

    if start_date:
        start_datetime = datetime.combine(
            start_date,
            time.min,
            tzinfo=timezone.utc,
        )
        filters.append(Prediction.created_at >= start_datetime)

    if end_date:
        end_datetime = datetime.combine(
            end_date + timedelta(days=1),
            time.min,
            tzinfo=timezone.utc,
        )
        filters.append(Prediction.created_at < end_datetime)

    total = db.scalar(
        select(func.count())
        .select_from(Prediction)
        .where(*filters)
    ) or 0

    offset = (page - 1) * limit

    predictions = db.scalars(
        select(Prediction)
        .where(*filters)
        .order_by(
            Prediction.created_at.desc(),
            Prediction.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    ).all()

    return PredictionHistoryPageResponse(
        items=[
            PredictionHistoryResponse.model_validate(item)
            for item in predictions
        ],
        total=total,
        page=page,
        limit=limit,
        total_pages=math.ceil(total / limit) if total else 0,
    )