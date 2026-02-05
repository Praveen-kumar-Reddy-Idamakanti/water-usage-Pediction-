"""
API Router - v1
Aggregates all v1 API endpoints
"""

from fastapi import APIRouter
from api.v1.endpoints import predictions, health, analytics

api_router = APIRouter()

# Include prediction endpoints
api_router.include_router(
    predictions.router,
    prefix="/predictions",
    tags=["predictions"]
)

# Include health endpoints
api_router.include_router(
    health.router,
    prefix="/health",
    tags=["health"]
)

# Include analytics endpoints
api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["analytics"]
)
