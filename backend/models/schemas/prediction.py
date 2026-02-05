"""
Pydantic Schemas for API Request/Response Models
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime


class PredictionRequest(BaseModel):
    """Request model for single prediction"""
    features: Dict[str, Any] = Field(..., description="Input features for prediction")
    model_type: Optional[str] = Field("ridge", description="Model type to use")


class PredictionResponse(BaseModel):
    """Response model for prediction"""
    prediction_id: str
    prediction: Optional[float]
    confidence: float
    model_used: str
    processing_time_ms: float
    timestamp: str
    features_processed: int
    status: str
    error: Optional[str] = None


class BatchPredictionRequest(BaseModel):
    """Request model for batch prediction"""
    records: List[Dict[str, Any]] = Field(..., description="List of feature records")
    model_type: Optional[str] = Field("ridge", description="Model type to use")


class BatchPredictionResponse(BaseModel):
    """Response model for batch prediction"""
    batch_id: str
    predictions: List[Dict[str, Any]]
    total_processed: int
    processing_time_ms: float
    model_used: str
    status: str
    errors: Optional[List[str]] = None


class ModelInfoResponse(BaseModel):
    """Response model for model information"""
    name: str
    type: str
    accuracy: float
    validation_metrics: Dict[str, Any]
    test_metrics: Dict[str, Any]
    training_time_seconds: float
    status: str
    features_count: int
    size_mb: float
    error: Optional[str] = None


class ModelsListResponse(BaseModel):
    """Response model for models list"""
    models: List[ModelInfoResponse]
    total_models: int
    error: Optional[str] = None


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


class DataValidationRequest(BaseModel):
    """Request model for data validation"""
    features: Dict[str, Any] = Field(..., description="Features to validate")
    validation_level: Optional[str] = Field("basic", description="Validation level")


class DataValidationResponse(BaseModel):
    """Response model for data validation"""
    is_valid: bool
    validation_errors: List[str]
    warnings: List[str]
    feature_statistics: Dict[str, Any]


class AnalyticsResponse(BaseModel):
    """Response model for analytics"""
    period: Dict[str, Any]
    model_performance: Dict[str, Any]
    usage_patterns: Dict[str, Any]
    total_predictions: int
    average_confidence: float


class UserResponse(BaseModel):
    """Response model for user information"""
    id: str
    username: str
    email: str
    is_active: bool
    predictions_count: int
    created_at: str
    updated_at: str


class PredictionHistoryResponse(BaseModel):
    """Response model for prediction history"""
    predictions: List[Dict[str, Any]]
    total_count: int
    page: int
    page_size: int
