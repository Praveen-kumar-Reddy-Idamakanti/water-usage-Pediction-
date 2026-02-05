"""
Model Service - Model management and database operations
"""

import uuid
import json
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

from models.database.models import ModelMetrics, get_db
from utils.ai_integration import ai_integration

logger = logging.getLogger(__name__)


class ModelService:
    """Service for model management and database operations"""
    
    def __init__(self):
        self.ai_integration = ai_integration
    
    async def get_model_info(self, model_name: str, db=None) -> Dict[str, Any]:
        """
        Get detailed information about a model
        
        Args:
            model_name: Name of the model
            db: Database session (optional)
            
        Returns:
            Model information
        """
        try:
            # Try to get from database first
            if db:
                db_model = db.query(ModelMetrics).filter(ModelMetrics.model_name == model_name).first()
                if db_model:
                    return db_model.to_dict()
            
            # Get from AI integration
            ai_info = await self.ai_integration.get_model_metrics(model_name)
            
            # Convert to expected format
            return {
                "name": model_name,
                "type": ai_info.get("model_type", "Unknown"),
                "accuracy": ai_info.get("validation_metrics", {}).get("r2", 0.0),
                "validation_metrics": ai_info.get("validation_metrics", {}),
                "test_metrics": ai_info.get("test_metrics", {}),
                "training_time_seconds": ai_info.get("training_time", 0),
                "status": "active",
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
    
    async def list_models(self, db=None) -> Dict[str, Any]:
        """
        List all available models
        
        Args:
            db: Database session (optional)
            
        Returns:
            List of available models
        """
        try:
            # Get available models from AI integration
            available_models = await self.ai_integration.get_available_models()
            models_info = []
            
            for model_name in available_models:
                model_info = await self.get_model_info(model_name, db)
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
    
    async def save_model_metrics(self, model_name: str, metrics: Dict[str, Any], db=None) -> bool:
        """
        Save model metrics to database
        
        Args:
            model_name: Name of the model
            metrics: Model metrics dictionary
            db: Database session (optional)
            
        Returns:
            Success status
        """
        try:
            if not db:
                return False
            
            # Check if model already exists
            existing_model = db.query(ModelMetrics).filter(ModelMetrics.model_name == model_name).first()
            
            if existing_model:
                # Update existing model
                existing_model.accuracy = metrics.get("accuracy", 0.0)
                existing_model.rmse = metrics.get("rmse", 0.0)
                existing_model.mae = metrics.get("mae", 0.0)
                existing_model.training_time_seconds = metrics.get("training_time_seconds", 0)
                existing_model.features_count = metrics.get("features_count", 0)
                existing_model.model_size_mb = metrics.get("model_size_mb", 0)
                existing_model.validation_metrics = json.dumps(metrics.get("validation_metrics", {}))
                existing_model.test_metrics = json.dumps(metrics.get("test_metrics", {}))
                existing_model.hyperparameters = json.dumps(metrics.get("hyperparameters", {}))
                existing_model.updated_at = datetime.utcnow()
            else:
                # Create new model record
                new_model = ModelMetrics(
                    model_name=model_name,
                    accuracy=metrics.get("accuracy", 0.0),
                    rmse=metrics.get("rmse", 0.0),
                    mae=metrics.get("mae", 0.0),
                    training_time_seconds=metrics.get("training_time_seconds", 0),
                    features_count=metrics.get("features_count", 0),
                    model_size_mb=metrics.get("model_size_mb", 0),
                    validation_metrics=json.dumps(metrics.get("validation_metrics", {})),
                    test_metrics=json.dumps(metrics.get("test_metrics", {})),
                    hyperparameters=json.dumps(metrics.get("hyperparameters", {}))
                )
                db.add(new_model)
            
            db.commit()
            logger.info(f"Saved model metrics for {model_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model metrics for {model_name}: {e}")
            if db:
                db.rollback()
            return False
    
    async def update_model_status(self, model_name: str, status: str, db=None) -> bool:
        """
        Update model status
        
        Args:
            model_name: Name of the model
            status: New status
            db: Database session (optional)
            
        Returns:
            Success status
        """
        try:
            if not db:
                return False
            
            model = db.query(ModelMetrics).filter(ModelMetrics.model_name == model_name).first()
            if model:
                model.status = status
                model.updated_at = datetime.utcnow()
                db.commit()
                logger.info(f"Updated model status for {model_name} to {status}")
                return True
            else:
                logger.warning(f"Model {model_name} not found in database")
                return False
                
        except Exception as e:
            logger.error(f"Error updating model status for {model_name}: {e}")
            if db:
                db.rollback()
            return False
    
    async def get_model_performance_history(self, model_name: str, db=None) -> List[Dict[str, Any]]:
        """
        Get model performance history (placeholder for future implementation)
        
        Args:
            model_name: Name of the model
            db: Database session (optional)
            
        Returns:
            Performance history
        """
        # This would be implemented with a separate table for tracking performance over time
        # For now, return current metrics
        model_info = await self.get_model_info(model_name, db)
        return [model_info] if model_info else []


# Create global model service instance
model_service = ModelService()
