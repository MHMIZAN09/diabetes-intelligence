from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.ml.model_loader import load_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Application startup
    print("Starting Diabetes Prediction ML Service...")

    model = load_model()

    app.state.ml_model = model

    print("ML model loaded successfully.")

    yield

    # Application shutdown
    print("Shutting down Diabetes Prediction ML Service...")

    app.state.ml_model = None

    print("Application shutdown completed.")
