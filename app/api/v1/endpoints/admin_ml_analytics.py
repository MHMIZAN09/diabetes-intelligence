from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.admin import get_current_admin
from app.db.session import get_db
from app.models import User

from app.schemas.admin_ml_analytics import (
    MLAnalyticsResponse,
    MLModelInfoResponse,
)

from app.services.admin_ml_analytics_service import (
    get_model_information,
    get_model_section,
)

router = APIRouter(
    prefix="/admin/ml-analytics",
    tags=["Admin ML Analytics"],
)


# 1. Evaluation Metrics
@router.get("/metrics", response_model=MLAnalyticsResponse)
def get_evaluation_metrics(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_section(db, "evaluation")


# 2. Confusion Matrix
@router.get("/confusion-matrix", response_model=MLAnalyticsResponse)
def get_confusion_matrix(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_section(db, "confusion_matrix")


# 3. ROC Curve
@router.get("/roc-curve", response_model=MLAnalyticsResponse)
def get_roc_curve(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_section(db, "roc_curve")


# 4. Precision Recall Curve
@router.get("/precision-recall", response_model=MLAnalyticsResponse)
def get_precision_recall_curve(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_section(db, "precision_recall_curve")


# 5. Feature Importance
@router.get("/feature-importance", response_model=MLAnalyticsResponse)
def get_feature_importance(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_section(db, "feature_importance")


# 6. Permutation Importance
@router.get("/permutation-importance", response_model=MLAnalyticsResponse)
def get_permutation_importance(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_section(db, "permutation_importance")


# 7. Dataset Analysis
@router.get("/dataset-analysis", response_model=MLAnalyticsResponse)
def get_dataset_analysis(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_section(db, "dataset_analysis")


# 8. Model Information
@router.get("/model-info", response_model=MLModelInfoResponse)
def get_model_info(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    return get_model_information(db)
