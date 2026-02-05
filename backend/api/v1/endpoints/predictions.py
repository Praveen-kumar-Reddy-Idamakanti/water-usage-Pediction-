"""
Prediction Endpoints
API endpoints for water usage predictions
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
import logging
import json
import uuid

from services.prediction_service import prediction_service
from services.data_service import data_service
from services.model_service import model_service
from models.database.models import Prediction, get_db
from models.schemas.prediction import (
    PredictionRequest, PredictionResponse, BatchPredictionRequest, 
    BatchPredictionResponse, DataValidationRequest, DataValidationResponse
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/single", response_model=PredictionResponse)
async def predict_single(request: PredictionRequest, db=Depends(get_db)):
    """
    Make a single water usage prediction
    
    Args:
        request: Prediction request with features and optional model type
        db: Database session
        
    Returns:
        Prediction result with metadata
    """
    try:
        logger.info(f"Received prediction request for model: {request.model_type}")
        
        # Validate features
        validation_result = await data_service.validate_features(request.features)
        if not validation_result["is_valid"]:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid features: {', '.join(validation_result['validation_errors'])}"
            )
        
        # Make prediction
        result = await prediction_service.predict_single(
            features=request.features,
            model_type=request.model_type
        )
        
        if result["status"] == "error":
            raise HTTPException(status_code=500, detail=result["error"])
        
        # Save prediction to database
        try:
            prediction_record = Prediction(
                id=result["prediction_id"],
                model_name=result["model_used"],
                features=json.dumps(request.features),
                prediction=result["prediction"],
                confidence=result["confidence"],
                processing_time_ms=result["processing_time_ms"],
                status=result["status"]
            )
            db.add(prediction_record)
            db.commit()
        except Exception as e:
            logger.error(f"Error saving prediction to database: {e}")
            db.rollback()
        
        logger.info(f"Prediction completed: {result['prediction_id']}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in prediction: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest, db=Depends(get_db)):
    """
    Make batch water usage predictions
    
    Args:
        request: Batch prediction request
        db: Database session
        
    Returns:
        Batch prediction results
    """
    try:
        logger.info(f"Received batch prediction request for {len(request.records)} records")
        
        if len(request.records) > 1000:
            raise HTTPException(status_code=400, detail="Batch size cannot exceed 1000 records")
        
        batch_id = str(uuid.uuid4())
        predictions = []
        errors = []
        total_processing_time = 0
        
        for i, record in enumerate(request.records):
            try:
                # Validate features
                validation_result = await data_service.validate_features(record.get("features", {}))
                if not validation_result["is_valid"]:
                    errors.append(f"Record {i}: {', '.join(validation_result['validation_errors'])}")
                    continue
                
                # Make prediction
                result = await prediction_service.predict_single(
                    features=record.get("features", {}),
                    model_type=request.model_type
                )
                
                if result["status"] == "success":
                    predictions.append({
                        "record_id": record.get("record_id", str(i)),
                        "prediction": result["prediction"],
                        "confidence": result["confidence"],
                        "processing_time_ms": result["processing_time_ms"]
                    })
                    
                    # Save to database
                    try:
                        prediction_record = Prediction(
                            id=result["prediction_id"],
                            model_name=result["model_used"],
                            features=json.dumps(record.get("features", {})),
                            prediction=result["prediction"],
                            confidence=result["confidence"],
                            processing_time_ms=result["processing_time_ms"],
                            status=result["status"]
                        )
                        db.add(prediction_record)
                    except Exception as e:
                        logger.error(f"Error saving batch prediction to database: {e}")
                        db.rollback()
                    
                    total_processing_time += result["processing_time_ms"]
                else:
                    errors.append(f"Record {i}: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                errors.append(f"Record {i}: {str(e)}")
        
        # Commit all database changes
        try:
            db.commit()
        except Exception as e:
            logger.error(f"Error committing batch predictions: {e}")
            db.rollback()
        
        return BatchPredictionResponse(
            batch_id=batch_id,
            predictions=predictions,
            total_processed=len(predictions),
            processing_time_ms=total_processing_time,
            model_used=request.model_type,
            status="success" if not errors else "partial_success",
            errors=errors if errors else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in batch prediction: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/models", response_model=dict)
async def list_models(db=Depends(get_db)):
    """
    List all available models
    
    Returns:
        List of available models with their information
    """
    try:
        logger.info("Received request to list models")
        
        result = await model_service.list_models(db)
        return result
        
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(status_code=500, detail="Failed to list models")


@router.get("/models/{model_name}", response_model=dict)
async def get_model_info(model_name: str, db=Depends(get_db)):
    """
    Get detailed information about a specific model
    
    Args:
        model_name: Name of the model
        db: Database session
        
    Returns:
        Detailed model information
    """
    try:
        logger.info(f"Received request for model info: {model_name}")
        
        result = await model_service.get_model_info(model_name, db)
        
        if result.get("status") == "error" and result.get("error"):
            raise HTTPException(status_code=404, detail=f"Model {model_name} not found")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting model info for {model_name}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get model information")


@router.get("/sample-features")
async def get_sample_features():
    """
    Get sample features for testing
    
    Returns:
        Sample feature set for testing predictions
    """
    try:
        return await data_service.get_sample_features()
        
    except Exception as e:
        logger.error(f"Error getting sample features: {e}")
        raise HTTPException(status_code=500, detail="Failed to get sample features")


@router.post("/validate", response_model=DataValidationResponse)
async def validate_data(request: DataValidationRequest):
    """
    Validate input data
    
    Args:
        request: Data validation request
        
    Returns:
        Validation result
    """
    try:
        result = await data_service.validate_features(
            request.features, 
            request.validation_level
        )
        return DataValidationResponse(**result)
        
    except Exception as e:
        logger.error(f"Error validating data: {e}")
        raise HTTPException(status_code=500, detail="Failed to validate data")


@router.get("/history")
async def get_prediction_history(
    limit: int = 100, 
    offset: int = 0, 
    db=Depends(get_db)
):
    """
    Get prediction history
    
    Args:
        limit: Number of records to return
        offset: Number of records to skip
        db: Database session
        
    Returns:
        Prediction history
    """
    try:
        predictions = db.query(Prediction)\
            .order_by(Prediction.created_at.desc())\
            .offset(offset)\
            .limit(limit)\
            .all()
        
        total_count = db.query(Prediction).count()
        
        return {
            "predictions": [pred.to_dict() for pred in predictions],
            "total_count": total_count,
            "page": offset // limit + 1,
            "page_size": limit
        }
        
    except Exception as e:
        logger.error(f"Error getting prediction history: {e}")
        raise HTTPException(status_code=500, detail="Failed to get prediction history")
