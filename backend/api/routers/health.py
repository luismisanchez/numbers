"""FastAPI router for health check endpoint.

- GET /api/py/health — server and model health status
"""

from fastapi import APIRouter

from api.schemas.responses import HealthResponse
from api.services.ml_service import ml_service

router = APIRouter()


@router.get("/api/py/health", response_model=HealthResponse)
async def health():
    """Return server health status and model state."""
    state = ml_service.get_training_status()
    return HealthResponse(
        status="healthy",
        model_cached=ml_service._n_draws > 0,
        draws=ml_service.get_draws_count(),
        training_status=state["status"],
    )
