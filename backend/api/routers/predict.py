"""FastAPI router for prediction endpoints.

- GET /api/py/predict — main prediction (temporal or engine)
- GET /api/py/training/status — async training progress polling
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from api.schemas.responses import (
    PredictionResponse, PredictionItem, DreamResponse,
    WalkForwardReportResponse, TrainingStatusResponse,
    ProvenanceResponse,
)
from api.services.ml_service import ml_service

router = APIRouter()


@router.get("/api/py/predict", response_model=PredictionResponse)
async def predict(method: str = "temporal", top: int = 1):
    """Predict the next draw combination.

    If the model is not ready, returns 202 with Location header
    pointing to /api/py/training/status for progress polling.
    """
    ready = ml_service.get_or_train_model()
    if not ready:
        return JSONResponse(
            status_code=202,
            content={"status": "training", "detail": "Model is training"},
            headers={"Location": "/api/py/training/status"},
        )

    result = ml_service.predict(method=method, top_n=top)
    if result is None:
        # Still not ready — racing with training thread
        return JSONResponse(
            status_code=202,
            content={"status": "training", "detail": "Model is training"},
            headers={"Location": "/api/py/training/status"},
        )

    results_list, report = result

    # Build prediction items
    prediction_items = []
    for r in results_list:
        prediction_items.append(PredictionItem(
            numbers=r["numbers"],
            confidence=[round(c, 4) for c in r.get("confidence", [])],
        ))

    # Dream number
    from eurodreams.ml.predict import predict_dream
    dream_num, dream_conf = predict_dream()

    # Walk-forward report
    report_data = WalkForwardReportResponse()
    if report:
        report_data = WalkForwardReportResponse(
            mean_hits=round(report.mean_hits, 4),
            std_hits=round(report.std_hits, 4),
            baseline_mean_hits=round(report.baseline_mean_hits, 4),
            improvement=round(report.improvement, 4),
            mae=round(report.mae, 4),
            dist_distance=round(report.dist_distance, 4),
            n_draws=report.n_draws,
        )

    # Provenance
    prov = ml_service.get_provenance()
    provenance = ProvenanceResponse(
        source_url=prov.get("source_url", ""),
        retrieved_at=prov.get("retrieved_at", ""),
        parser_version=prov.get("parser_version", ""),
    )

    return PredictionResponse(
        prediction=prediction_items,
        dream=DreamResponse(number=dream_num, confidence=round(dream_conf, 4)),
        report=report_data,
        provenance=provenance,
    )


@router.get("/api/py/training/status", response_model=TrainingStatusResponse)
async def training_status():
    """Poll training progress: returns progress or completed prediction."""
    state = ml_service.get_training_status()
    return TrainingStatusResponse(
        status=state["status"],
        progress=state["progress"],
        total=state["total"],
        detail=state.get("detail"),
    )


@router.post("/api/py/retrain")
async def retrain():
    """Force model retraining. Invalidates cache and starts async training.

    Returns 202 with Location header pointing to /api/py/training/status
    for progress polling, or 409 if already training.
    """
    started = ml_service.force_retrain()
    if not started:
        raise HTTPException(
            status_code=409,
            detail="Model is already training",
        )
    return JSONResponse(
        status_code=202,
        content={"status": "training", "detail": "Retraining model"},
        headers={"Location": "/api/py/training/status"},
    )
