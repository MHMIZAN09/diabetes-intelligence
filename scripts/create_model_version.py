import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import select
from app.db.session import get_db
from app.models.model_version import ModelVersion


def main():
    db_generator = get_db()
    db = next(db_generator)

    try:
        existing = db.scalars(
            select(ModelVersion).where(ModelVersion.version == "1.0.0")
        ).first()

        if existing:
            print("Model version 1.0.0 already exists.")
            return

        model = ModelVersion(
            model_name="Diabetes Prediction Model",
            version="1.0.0",
            algorithm="RandomForestClassifier",
            metrics={},
            is_active=True,
        )

        db.add(model)
        db.commit()
        db.refresh(model)

        print("Model version created successfully!")
        print("ID:", model.id)
        print("Version:", model.version)
        print("Algorithm:", model.algorithm)
        print("Active:", model.is_active)

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
        db_generator.close()


if __name__ == "__main__":
    main()
