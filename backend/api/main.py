"""FastAPI application entrypoint for EuroDreams ML sidecar.

Exposes prediction endpoints under /api/py/.
Next.js rewrites /api/py/* → localhost:8000/api/py/*.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers.predict import router as predict_router
from api.routers.health import router as health_router
from api.routers.stats import router as stats_router
from api.routers.importance import router as importance_router

app = FastAPI(
    title="EuroDreams ML API",
    description="Sidecar API for Python ML backend. Provides predictions, "
                "statistics, and data provenance for the EuroDreams lottery analyzer.",
    version="0.1.0",
    docs_url="/api/py/docs",
    redoc_url="/api/py/redoc",
)

# CORS: allow Next.js dev server and production domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(predict_router)
app.include_router(health_router)
app.include_router(stats_router)
app.include_router(importance_router)
