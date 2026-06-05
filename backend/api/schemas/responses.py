"""Pydantic models for FastAPI response schemas."""

from pydantic import BaseModel
from typing import Any, Optional


class PredictionItem(BaseModel):
    """A single predicted combination with confidence scores."""
    numbers: list[int]
    confidence: list[float]


class DreamResponse(BaseModel):
    """Predicted dream number with confidence."""
    number: int
    confidence: float


class WalkForwardReportResponse(BaseModel):
    """Metrics from walk-forward validation."""
    mean_hits: float = 0.0
    std_hits: float = 0.0
    baseline_mean_hits: float = 0.0
    improvement: float = 0.0
    mae: float = 0.0
    dist_distance: float = 0.0
    n_draws: int = 0


class ProvenanceResponse(BaseModel):
    """Data provenance information."""
    source_url: str = ""
    retrieved_at: str = ""
    parser_version: str = ""


class PredictionResponse(BaseModel):
    """Full prediction response."""
    prediction: list[PredictionItem]
    dream: DreamResponse
    report: WalkForwardReportResponse
    provenance: ProvenanceResponse
    disclaimer: str = (
        "Esta herramienta es educativa. La lotería es un juego de azar. "
        "No predice resultados futuros con precisión útil para apuestas."
    )


class TrainingStatusResponse(BaseModel):
    """Status of async model training."""
    status: str  # "idle", "training", "complete", "error"
    progress: int = 0
    total: int = 0
    result: Optional[PredictionResponse] = None
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    """Server health check response."""
    status: str = "healthy"
    model_cached: bool = False
    draws: int = 0
    training_status: str = "idle"


class HotColdItem(BaseModel):
    """A number with its frequency count and percentage."""
    number: int
    count: int
    pct: float


class DreamFrequencyItem(BaseModel):
    """Dream number frequency."""
    dream: int
    count: int
    pct: float


class StatsResponse(BaseModel):
    """Summary statistics response."""
    total_draws: int = 0
    date_range: dict[str, str] = {"first": "", "last": ""}
    hot_numbers: list[HotColdItem] = []
    cold_numbers: list[HotColdItem] = []
    dream_frequencies: list[DreamFrequencyItem] = []


class ErrorResponse(BaseModel):
    """Error response."""
    detail: str


class FeatureItem(BaseModel):
    """A single feature with its importance score and category."""
    name: str
    importance: float
    category: str  # "gaps" | "frecuencias" | "meta" | "frankenstein"


class FeatureImportanceResponse(BaseModel):
    """Feature importance analysis from the cached model."""
    features: list[FeatureItem]
    n_features: int
    model_type: str  # "baseline" | "frankenstein"
    n_estimators: int = 40
