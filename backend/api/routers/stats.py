"""FastAPI router for stats and provenance endpoints.

- GET /api/py/stats — summary statistics of historical draws
- GET /api/py/provenance — data provenance information
"""

from fastapi import APIRouter

from api.schemas.responses import (
    StatsResponse, HotColdItem, DreamFrequencyItem, ProvenanceResponse,
)
from api.services.ml_service import ml_service

router = APIRouter()


@router.get("/api/py/stats", response_model=StatsResponse)
async def stats():
    """Return summary statistics from the historical draws database."""
    raw = ml_service.get_stats()

    hot = [
        HotColdItem(number=item["number"], count=item["count"], pct=round(item["pct"], 1))
        for item in raw.get("hot_numbers", [])
    ]
    cold = [
        HotColdItem(number=item["number"], count=item["count"], pct=round(item["pct"], 1))
        for item in raw.get("cold_numbers", [])
    ]
    dreams = [
        DreamFrequencyItem(dream=item["dream"], count=item["count"], pct=round(item["pct"], 1))
        for item in raw.get("dream_frequencies", [])
    ]

    return StatsResponse(
        total_draws=raw.get("total_draws", 0),
        date_range=raw.get("date_range", {"first": "", "last": ""}),
        hot_numbers=hot,
        cold_numbers=cold,
        dream_frequencies=dreams,
    )


@router.get("/api/py/provenance", response_model=ProvenanceResponse)
async def provenance():
    """Return data provenance: source URL, retrieval timestamp, parser version."""
    prov = ml_service.get_provenance()
    return ProvenanceResponse(
        source_url=prov.get("source_url", ""),
        retrieved_at=prov.get("retrieved_at", ""),
        parser_version=prov.get("parser_version", ""),
    )
