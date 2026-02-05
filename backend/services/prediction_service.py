"""
Prediction Service
Core prediction logic coordinating with AI folder
"""

import uuid
import time
from typing import Dict, Any, Optional
import logging
from datetime import datetime

from utils.ai_integration import ai_integration

logger = logging.getLogger(__name__)


class PredictionService:
    """Service for handling water usage predictions"""
    
    def __init__(self):
        self.ai_integration = ai_integration
    
    async def predict_single(self, features: Dict[str, Any], model_type: str = "ridge") -> Dict[str, Any]:
        """
        Make a single water usage prediction
        
        Args:
            features: Raw input features
            model_type: Model to use for prediction
            
        Returns:
            Prediction result with metadata
        """
        start_time = time.time()
        prediction_id = str(uuid.uuid4())
        
        try:
            # Validate model type
            available_models = await self.ai_integration.get_available_models()
            if model_type not in available_models:
                model_type = available_models[0] if available_models else "ridge"
                logger.warning(f"Model {model_type} not available, using {model_type}")
            
            # Load model
            model = await self.ai_integration.load_model(model_type)
            
            # Preprocess features
            processed_features = await self.ai_integration.preprocess_features(features)
            logger.info(f"Processed features for {model_type}: {list(processed_features.keys())}")
            
            # Make prediction
            prediction = await self.ai_integration.predict(model, processed_features)
            logger.info(f"Raw prediction from {model_type}: {prediction}")
            
            # Get model metrics
            model_metrics = await self.ai_integration.get_model_metrics(model_type)
            confidence = model_metrics.get("validation_metrics", {}).get("r2", 0.99)
            
            # Calculate processing time
            processing_time_ms = (time.time() - start_time) * 1000
            
            result = {
                "prediction_id": prediction_id,
                "prediction": prediction,
                "confidence": confidence,
                "model_used": model_type,
                "processing_time_ms": round(processing_time_ms, 2),
                "timestamp": datetime.utcnow().isoformat(),
                "features_processed": len(processed_features),
                "status": "success"
            }
            
            logger.info(f"Prediction {prediction_id} completed in {processing_time_ms:.2f}ms")
            return result
            
        except Exception as e:
            processing_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Error in prediction {prediction_id}: {e}")
            
            return {
                "prediction_id": prediction_id,
                "prediction": None,
                "confidence": 0.0,
                "model_used": model_type,
                "processing_time_ms": round(processing_time_ms, 2),
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
                "status": "error"
            }
    
    async def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get detailed information about a model"""
        try:
            # Get model metrics
            metrics = await self.ai_integration.get_model_metrics(model_name)
            
            # Check if model is available
            available_models = await self.ai_integration.get_available_models()
            is_available = model_name in available_models
            
            return {
                "name": model_name,
                "type": metrics.get("model_type", "Unknown"),
                "accuracy": metrics.get("validation_metrics", {}).get("r2", 0.0),
                "validation_metrics": metrics.get("validation_metrics", {}),
                "test_metrics": metrics.get("test_metrics", {}),
                "training_time_seconds": metrics.get("training_time", 0),
                "status": "active" if is_available else "unavailable",
                "features_count": 51,  # Based on AI folder
                "size_mb": 1.0  # Estimated
            }
            
        except Exception as e:
            logger.error(f"Error getting model info for {model_name}: {e}")
            return {
                "name": model_name,
                "type": "Unknown",
                "accuracy": 0.0,
                "status": "error",
                "error": str(e)
            }
    
    async def list_models(self) -> Dict[str, Any]:
        """List all available models"""
        try:
            available_models = await self.ai_integration.get_available_models()
            models_info = []
            
            for model_name in available_models:
                model_info = await self.get_model_info(model_name)
                models_info.append(model_info)
            
            return {
                "models": models_info,
                "total_models": len(models_info)
            }
            
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return {
                "models": [],
                "total_models": 0,
                "error": str(e)
            }


# Create global prediction service instance
prediction_service = PredictionService()
