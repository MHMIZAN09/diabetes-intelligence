from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    admin_ml_analytics,
    analytics,
    auth,
    health,
    prediction,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(prediction.router)
api_router.include_router(analytics.router)
api_router.include_router(admin.router)
api_router.include_router(admin_ml_analytics.router)
