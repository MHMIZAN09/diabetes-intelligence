import json
import sys
from pathlib import Path
from typing import Any

from sqlalchemy import select

# --------------------------------------------------
# Project configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.db.session import get_db
from app.models.model_version import ModelVersion

JSON_PATH = PROJECT_ROOT / "ml_artifacts" / "evaluation.json"

REQUIRED_SECTIONS = {
    "evaluation",
    "confusion_matrix",
    "roc_curve",
    "precision_recall_curve",
    "feature_importance",
    "permutation_importance",
    "dataset_analysis",
    "model_info",
}


# --------------------------------------------------
# Utility functions
# --------------------------------------------------


def normalize_algorithm(value: str) -> str:
    """Normalize algorithm names for comparison."""
    return value.lower().replace(" ", "").replace("_", "").replace("-", "")


def load_evaluation_artifact() -> dict[str, Any]:
    """Load and validate the ML evaluation JSON."""

    if not JSON_PATH.exists():
        raise FileNotFoundError(f"Evaluation artifact not found: {JSON_PATH}")

    try:
        with JSON_PATH.open("r", encoding="utf-8") as file:
            artifact = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON file: {exc}") from exc

    if not isinstance(artifact, dict):
        raise ValueError("Evaluation JSON must contain an object.")

    missing_sections = REQUIRED_SECTIONS - artifact.keys()

    if missing_sections:
        raise ValueError(f"Missing JSON sections: {sorted(missing_sections)}")

    for section in REQUIRED_SECTIONS:
        if not isinstance(artifact[section], dict):
            raise ValueError(f"Invalid section format: {section} must be an object.")

    return artifact


# --------------------------------------------------
# Database functions
# --------------------------------------------------


def get_active_model(db) -> ModelVersion:
    """Retrieve the active ML model."""

    statement = (
        select(ModelVersion)
        .where(ModelVersion.is_active.is_(True))
        .order_by(ModelVersion.created_at.desc())
    )

    model = db.scalars(statement).first()

    if model is None:
        raise RuntimeError("No active model found in the database.")

    return model


def validate_model(
    model: ModelVersion,
    model_info: dict[str, Any],
) -> None:
    """Validate database model against evaluation artifact."""

    json_version = str(model_info.get("version", ""))
    json_algorithm = str(model_info.get("algorithm", ""))

    if model.version != json_version:
        raise ValueError(
            f"Model version mismatch: " f"database={model.version}, JSON={json_version}"
        )

    if normalize_algorithm(model.algorithm) != normalize_algorithm(json_algorithm):
        raise ValueError(
            f"Model algorithm mismatch: "
            f"database={model.algorithm}, JSON={json_algorithm}"
        )


def import_metrics(
    db,
    model: ModelVersion,
    artifact: dict[str, Any],
) -> None:
    """Import evaluation artifacts into ModelVersion.metrics."""

    metrics = dict(model.metrics or {})

    sections_to_import = REQUIRED_SECTIONS

    for section in sections_to_import:
        metrics[section] = artifact[section]

    model.metrics = metrics

    db.commit()
    db.refresh(model)


# --------------------------------------------------
# Main function
# --------------------------------------------------


def main() -> None:

    print("=" * 55)
    print("DIABETES ML ANALYTICS IMPORT")
    print("=" * 55)

    db_generator = get_db()
    db = next(db_generator)

    try:
        print("\n[1/4] Loading evaluation artifact...")

        artifact = load_evaluation_artifact()

        print("Evaluation JSON loaded successfully.")

        print("\n[2/4] Finding active model...")

        model = get_active_model(db)

        print(f"Model: {model.model_name}")
        print(f"Version: {model.version}")
        print(f"Algorithm: {model.algorithm}")

        print("\n[3/4] Validating model information...")

        validate_model(
            model=model,
            model_info=artifact["model_info"],
        )

        print("Model validation successful.")

        print("\n[4/4] Importing evaluation metrics...")

        import_metrics(
            db=db,
            model=model,
            artifact=artifact,
        )

        print("\n" + "=" * 55)
        print("ML ANALYTICS IMPORT SUCCESSFUL")
        print("=" * 55)

        print(f"Model Name: {model.model_name}")
        print(f"Version: {model.version}")
        print(f"Algorithm: {model.algorithm}")
        print(f"Active: {model.is_active}")

        print("\nImported sections:")

        for section in sorted(REQUIRED_SECTIONS):
            print(f"  [OK] {section}")

        print("\nTotal sections imported:", len(REQUIRED_SECTIONS))

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
        db_generator.close()


if __name__ == "__main__":
    main()
