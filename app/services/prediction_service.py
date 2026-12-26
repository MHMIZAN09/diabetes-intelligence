from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ml.predictor import predict_diabetes
from app.models import ModelVersion, Prediction, User
from app.schemas.prediction import PredictionRequest, PredictionResponse


def create_prediction(
    db: Session,
    user: User,
    model,
    payload: PredictionRequest,
) -> PredictionResponse:

    # Generate prediction
    try:
        features = payload.model_dump()

        result = predict_diabetes(
            model=model,
            features=features,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Prediction service failed.",
        ) from error

    # Find active model version
    active_model = db.scalar(
        select(ModelVersion).where(ModelVersion.is_active.is_(True)).limit(1)
    )

    if active_model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No active ML model version found.",
        )

    # Prepare database record
    prediction = Prediction(
        user_id=user.id,
        model_version_id=active_model.id,
        pregnancies=payload.pregnancies,
        glucose=payload.glucose,
        blood_pressure=payload.blood_pressure,
        skin_thickness=payload.skin_thickness,
        insulin=payload.insulin,
        bmi=payload.bmi,
        diabetes_pedigree_function=payload.diabetes_pedigree_function,
        age=payload.age,
        prediction=result["prediction"],
        probability=Decimal(str(result["probability"])),
    )

    # Save prediction
    try:
        db.add(prediction)
        db.commit()

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save prediction.",
        ) from error

    return PredictionResponse(**result)
