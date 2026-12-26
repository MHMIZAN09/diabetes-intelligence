from typing import Any

FEATURE_ORDER = [
    "pregnancies",
    "glucose",
    "blood_pressure",
    "skin_thickness",
    "insulin",
    "bmi",
    "diabetes_pedigree_function",
    "age",
]


def predict_diabetes(
    model: Any,
    features: dict[str, float],
) -> dict[str, Any]:

    try:
        input_data = [[float(features[name]) for name in FEATURE_ORDER]]

        prediction = int(model.predict(input_data)[0])

        probabilities = model.predict_proba(input_data)[0]

        probability = float(probabilities[1])

        return {
            "prediction": prediction,
            "class_label": ("Diabetic" if prediction == 1 else "Non-Diabetic"),
            "probability": round(probability, 4),
        }

    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(f"Invalid prediction input: {error}") from error

    except Exception as error:
        raise RuntimeError(f"Prediction failed: {error}") from error
