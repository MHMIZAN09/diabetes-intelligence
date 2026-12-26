from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.model_version import ModelVersion

ALLOWED_SECTIONS = {
    "evaluation",
    "confusion_matrix",
    "roc_curve",
    "precision_recall_curve",
    "feature_importance",
    "permutation_importance",
    "dataset_analysis",
}


def get_active_model(db: Session) -> ModelVersion:
    statement = (
        select(ModelVersion)
        .where(ModelVersion.is_active.is_(True))
        .order_by(ModelVersion.created_at.desc())
    )

    model = db.scalars(statement).first()

    if model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active ML model found.",
        )

    return model


def get_model_section(
    db: Session,
    section: str,
) -> dict[str, Any]:

    if section not in ALLOWED_SECTIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid analytics section.",
        )

    model = get_active_model(db)
    metrics = model.metrics or {}

    if not isinstance(metrics, dict):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invalid model metrics format.",
        )

    data = metrics.get(section)

    if data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{section} data not found for active model.",
        )

    return {
        "model_name": model.model_name,
        "version": model.version,
        "algorithm": model.algorithm,
        "data": data,
    }


def get_model_information(db: Session) -> dict[str, Any]:

    model = get_active_model(db)

    return {
        "model_name": model.model_name,
        "version": model.version,
        "algorithm": model.algorithm,
        "is_active": model.is_active,
        "created_at": model.created_at,
    }
