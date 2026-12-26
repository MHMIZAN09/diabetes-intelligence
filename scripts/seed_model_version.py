from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import ModelVersion

MODEL_VERSION = "1.0.0"

MODEL_METRICS = {
    "accuracy": 0.7338,
    "precision": 0.5970,
    "recall": 0.7407,
    "f1_score": 0.6612,
    "roc_auc": 0.8204,
    "average_precision": 0.7007,
    "cv_f1_score": 0.6985,
}


def seed_model_version() -> None:
    with SessionLocal.begin() as db:
        model_versions = db.scalars(select(ModelVersion)).all()

        # Deactivate existing models
        for model in model_versions:
            model.is_active = False

        # Find existing version
        model = db.scalar(
            select(ModelVersion).where(ModelVersion.version == MODEL_VERSION)
        )

        if model is None:
            model = ModelVersion(
                model_name="Diabetes Random Forest",
                version=MODEL_VERSION,
                algorithm="RandomForestClassifier",
                metrics=MODEL_METRICS,
                is_active=True,
            )

            db.add(model)
            print("Model version created successfully.")

        else:
            model.metrics = MODEL_METRICS
            model.is_active = True
            print("Existing model version activated.")

        db.flush()

        print("Model ID:", model.id)
        print("Model Version:", model.version)
        print("Active:", model.is_active)


if __name__ == "__main__":
    seed_model_version()
