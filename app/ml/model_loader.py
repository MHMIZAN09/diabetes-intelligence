
import joblib

from pathlib import Path

from app.core.config import settings


def load_model():
    model_path: Path = settings.model_file_path

    if not model_path.exists():
        raise FileNotFoundError(
            f"ML model not found at: {model_path}"
        )

    try:
        model = joblib.load(model_path)

        if not hasattr(model, "predict"):
            raise ValueError(
                "Loaded file is not a valid ML model."
            )

        return model

    except Exception as error:
        raise RuntimeError(
            f"Failed to load ML model: {error}"
        ) from error
