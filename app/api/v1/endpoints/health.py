from fastapi import APIRouter, Request, status

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/", status_code=status.HTTP_200_OK)
async def health_check(request: Request):
    model = getattr(request.app.state, "ml_model", None)

    model_loaded = model is not None

    return {
        "success": True,
        "status": "healthy" if model_loaded else "degraded",
        "service": "Diabetes Prediction ML Service",
        "model_loaded": model_loaded,
    }
