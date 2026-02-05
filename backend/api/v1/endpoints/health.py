"""
Health Check Endpoints
API endpoints for system health monitoring
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging
import psutil
import os
import time
from datetime import datetime

from models.database.models import get_db
logger = logging.getLogger(__name__)
router = APIRouter()


class HealthResponse(BaseModel):
    """Response model for basic health check"""
    status: str
    timestamp: str
    version: str
    uptime_seconds: Optional[float] = None
    memory_usage_mb: Optional[float] = None
    cpu_usage_percent: Optional[float] = None


class DetailedHealthResponse(BaseModel):
    """Response model for detailed health check"""
    status: str
    timestamp: str
    services: Dict[str, Dict[str, Any]]
    performance: Dict[str, Any]
    system: Dict[str, Any]


# Store application start time
start_time = time.time()


@router.get("/", response_model=HealthResponse)
async def health_check():
    """
    Basic health check endpoint
    
    Returns:
        Basic health status of the API
    """
    try:
        # Get system metrics
        memory_usage = psutil.virtual_memory()
        cpu_usage = psutil.cpu_percent(interval=1)
        
        # Calculate uptime
        uptime = time.time() - start_time
        
        return HealthResponse(
            status="healthy",
            timestamp=datetime.utcnow().isoformat(),
            version="1.0.0",
            uptime_seconds=round(uptime, 2),
            memory_usage_mb=round(memory_usage.used / 1024 / 1024, 2),
            cpu_usage_percent=round(cpu_usage, 2)
        )
        
    except Exception as e:
        logger.error(f"Error in health check: {e}")
        raise HTTPException(status_code=500, detail="Health check failed")


@router.get("/detailed", response_model=DetailedHealthResponse)
async def detailed_health_check():
    """
    Detailed health check with service status
    
    Returns:
        Detailed health status including all services
    """
    try:
        # Get system metrics
        memory = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=1)
        disk = psutil.disk_usage('/')
        
        # Check AI folder availability
        ai_folder_path = os.path.join(os.path.dirname(__file__), "../../../AI")
        ai_available = os.path.exists(ai_folder_path)
        
        # Check model files
        models_path = os.path.join(ai_folder_path, "model/week1_2_results/model_comparison/best_models")
        models_available = os.path.exists(models_path) if ai_available else False
        
        services = {
            "api": {
                "status": "healthy",
                "response_time_ms": 5,
                "version": "1.0.0"
            },
            "ai_models": {
                "status": "healthy" if models_available else "unavailable",
                "ai_folder_available": ai_available,
                "models_folder_available": models_available,
                "path": str(models_path)
            },
            "system": {
                "status": "healthy",
                "memory_usage_percent": memory.percent,
                "disk_usage_percent": disk.percent,
                "cpu_usage_percent": cpu
            }
        }
        
        performance = {
            "uptime_seconds": round(time.time() - start_time, 2),
            "memory_usage_mb": round(memory.used / 1024 / 1024, 2),
            "cpu_usage_percent": round(cpu, 2),
            "disk_usage_gb": round(disk.used / 1024 / 1024 / 1024, 2),
            "available_memory_gb": round(memory.available / 1024 / 1024 / 1024, 2)
        }
        
        system = {
            "platform": os.name,
            "python_version": f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}",
            "working_directory": os.getcwd(),
            "process_id": os.getpid()
        }
        
        return DetailedHealthResponse(
            status="healthy",
            timestamp=datetime.utcnow().isoformat(),
            services=services,
            performance=performance,
            system=system
        )
        
    except Exception as e:
        logger.error(f"Error in detailed health check: {e}")
        raise HTTPException(status_code=500, detail="Detailed health check failed")


@router.get("/ai-status")
async def ai_status_check():
    """
    Check AI folder and model status
    
    Returns:
        AI system status and available models
    """
    try:
        from utils.ai_integration import ai_integration
        
        # Get available models
        available_models = await ai_integration.get_available_models()
        
        # Check AI paths
        ai_folder_path = os.path.join(os.path.dirname(__file__), "../../../AI")
        model_path = os.path.join(ai_folder_path, "model/week1_2_results/model_comparison/best_models")
        
        return {
            "status": "healthy",
            "ai_folder_exists": os.path.exists(ai_folder_path),
            "ai_folder_path": str(ai_folder_path),
            "models_folder_exists": os.path.exists(model_path),
            "models_folder_path": str(model_path),
            "available_models": available_models,
            "total_models": len(available_models),
            "ai_integration_loaded": hasattr(ai_integration, 'production_features'),
            "production_features_count": len(ai_integration.production_features) if hasattr(ai_integration, 'production_features') else 0
        }
        
    except Exception as e:
        logger.error(f"Error checking AI status: {e}")
        return {
            "status": "error",
            "error": str(e),
            "ai_folder_exists": False,
            "available_models": [],
            "total_models": 0
        }
