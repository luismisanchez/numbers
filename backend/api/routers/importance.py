"""FastAPI router for feature importance endpoint.

- GET /api/py/feature-importance — feature importances from cached model
"""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from api.schemas.responses import (
    FeatureImportanceResponse, FeatureItem,
)
from api.services.ml_service import ml_service

router = APIRouter()


@router.get("/api/py/feature-importance", response_model=FeatureImportanceResponse)
async def feature_importance(top: int = 15):
    """Return feature importances from the cached temporal model.

    If the model is not ready, returns 202 with training status.

    Args:
        top: Number of top features to return (default 15, 0 = all).
    """
    result = ml_service.get_feature_importance(top=top)
    if result is None:
        return JSONResponse(
            status_code=202,
            content={"status": "training", "detail": "Model is training"},
        )

    # Get model type
    model_type = "baseline"
    # Check if frankenstein features are present by looking at feature count
    import json
    import os
    from eurodreams.ml.predict import COMPARISON_RESULT_PATH
    try:
        if os.path.exists(COMPARISON_RESULT_PATH):
            with open(COMPARISON_RESULT_PATH) as f:
                cr = json.load(f)
                model_type = cr.get("winner", "baseline")
    except Exception:
        pass

    features = [
        FeatureItem(name=item["name"], importance=item["importance"], category=item["category"])
        for item in result
    ]

    return FeatureImportanceResponse(
        features=features,
        n_features=ml_service.get_feature_count(),
        model_type=model_type,
        n_estimators=40,
    )
