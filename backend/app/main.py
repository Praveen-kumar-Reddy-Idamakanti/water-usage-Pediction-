"""
FastAPI Application - Water Usage Prediction System
Main entry point for the backend API
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from datetime import datetime

# Try to import the full API, fall back to basic if modules not available
try:
    from api.v1.api import api_router
    from app.core.config import settings
    from app.core.logging import setup_logging
    
    # Setup logging
    setup_logging()
    logger = setup_logging()
    FULL_API_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import full API modules: {e}")
    print("Running in basic mode...")
    logger = None
    FULL_API_AVAILABLE = False

# Create FastAPI application
if FULL_API_AVAILABLE:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description="Water Usage Prediction API - ML-powered water consumption forecasting",
        version=settings.VERSION,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url=f"{settings.API_V1_STR}/docs",
        redoc_url=f"{settings.API_V1_STR}/redoc"
    )
else:
    app = FastAPI(
        title="Water Usage Prediction API - Basic Mode",
        description="Basic version of the water usage prediction API",
        version="1.0.0"
    )

# Configure CORS
if FULL_API_AVAILABLE:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_HOSTS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include API router if available
if FULL_API_AVAILABLE:
    app.include_router(api_router, prefix=settings.API_V1_STR)


@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    if FULL_API_AVAILABLE:
        logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")
        logger.info(f"Environment: {settings.ENVIRONMENT}")
        logger.info(f"Debug mode: {settings.DEBUG}")
        
        # Log AI model path
        ai_model_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../AI"))
        logger.info(f"AI models path: {ai_model_path}")
    else:
        print("Starting Water Usage Prediction API in Basic Mode")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    if FULL_API_AVAILABLE:
        logger.info("Shutting down Water Usage Prediction API")
    else:
        print("Shutting down Water Usage Prediction API")


@app.get("/")
async def root():
    """Root endpoint"""
    if FULL_API_AVAILABLE:
        return {
            "message": "Water Usage Prediction API",
            "version": settings.VERSION,
            "status": "running",
            "timestamp": datetime.utcnow().isoformat(),
            "docs": f"{settings.API_V1_STR}/docs",
            "mode": "full"
        }
    else:
        return {
            "message": "Water Usage Prediction API - Basic Mode",
            "version": "1.0.0",
            "status": "running",
            "timestamp": datetime.utcnow().isoformat(),
            "mode": "basic"
        }


@app.get("/health")
async def health():
    """Basic health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "mode": "full" if FULL_API_AVAILABLE else "basic"
    }


if __name__ == "__main__":
    if FULL_API_AVAILABLE:
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=settings.DEBUG,
            log_level="info"
        )
    else:
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
