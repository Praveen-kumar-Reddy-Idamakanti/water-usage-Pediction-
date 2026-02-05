"""
Data Service - Data processing and validation
"""

import json
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class DataService:
    """Service for data processing and validation"""
    
    def __init__(self):
        self.required_features = [
            'TOTAL_scaled', 'anomaly_label', 'is_anomaly', 'usage_std_scaled',
            'max_appliance_usage_scaled', 'Class_StFaucet_scaled'
        ]
    
    async def validate_features(self, features: Dict[str, Any], validation_level: str = "basic") -> Dict[str, Any]:
        """
        Validate input features
        
        Args:
            features: Input features to validate
            validation_level: Level of validation (basic or strict)
            
        Returns:
            Validation result with errors and warnings
        """
        errors = []
        warnings = []
        
        try:
            # Check if features dictionary is empty
            if not features:
                errors.append("Features dictionary cannot be empty")
                return {
                    "is_valid": False,
                    "validation_errors": errors,
                    "warnings": warnings,
                    "feature_statistics": {}
                }
            
            # Check for required features
            if validation_level == "strict":
                missing_features = [f for f in self.required_features if f not in features]
                if missing_features:
                    errors.append(f"Missing required features: {', '.join(missing_features)}")
            
            # Validate feature types and values
            feature_stats = {
                "total_features": len(features),
                "missing_values": 0,
                "outliers_detected": 0,
                "data_quality_score": 0.0
            }
            
            # Analyze each feature
            for key, value in features.items():
                # Check for missing values
                if value is None:
                    feature_stats["missing_values"] += 1
                
                # Check numeric features
                if isinstance(value, (int, float)):
                    # Check for outliers (basic check)
                    if abs(value) > 1000:  # Simple outlier detection
                        feature_stats["outliers_detected"] += 1
                        warnings.append(f"Feature '{key}' has unusually large value: {value}")
                    
                    # Check for negative values where inappropriate
                    if key.endswith('_scaled') and value < 0:
                        warnings.append(f"Scaled feature '{key}' has negative value: {value}")
            
            # Calculate data quality score
            total_features = len(features)
            if total_features > 0:
                quality_score = 1.0 - (feature_stats["missing_values"] / total_features)
                quality_score -= (feature_stats["outliers_detected"] / total_features) * 0.5
                feature_stats["data_quality_score"] = max(0.0, quality_score)
            
            # Determine overall validity
            is_valid = len(errors) == 0
            
            # Add warnings for basic validation
            if validation_level == "basic" and feature_stats["data_quality_score"] < 0.8:
                warnings.append("Data quality score is below 0.8")
            
            return {
                "is_valid": is_valid,
                "validation_errors": errors,
                "warnings": warnings,
                "feature_statistics": feature_stats
            }
            
        except Exception as e:
            logger.error(f"Error validating features: {e}")
            return {
                "is_valid": False,
                "validation_errors": [f"Validation error: {str(e)}"],
                "warnings": warnings,
                "feature_statistics": {}
            }
    
    async def preprocess_features(self, raw_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Preprocess raw features
        
        Args:
            raw_features: Raw input features
            
        Returns:
            Preprocessed features
        """
        try:
            processed_features = {}
            
            # Convert numeric features
            for key, value in raw_features.items():
                if isinstance(value, (int, float)):
                    processed_features[key] = float(value)
                elif isinstance(value, str):
                    # Try to convert string to float
                    try:
                        processed_features[key] = float(value)
                    except ValueError:
                        processed_features[key] = 0.0
                else:
                    processed_features[key] = 0.0
            
            # Add scaled versions if not present
            for key, value in raw_features.items():
                if not key.endswith('_scaled') and isinstance(value, (int, float)):
                    scaled_key = f"{key}_scaled"
                    if scaled_key not in processed_features:
                        # Simple scaling (could be improved)
                        processed_features[scaled_key] = float(value) / 100.0
            
            # Ensure required features exist
            for feature in self.required_features:
                if feature not in processed_features:
                    processed_features[feature] = 0.0
                    logger.warning(f"Added default value for missing feature: {feature}")
            
            return processed_features
            
        except Exception as e:
            logger.error(f"Error preprocessing features: {e}")
            # Return basic processed features
            return {f"{k}_scaled": float(v) if isinstance(v, (int, float)) else 0.0 
                   for k, v in raw_features.items()}
    
    async def get_sample_features(self) -> Dict[str, Any]:
        """
        Get sample features for testing
        
        Returns:
            Sample feature set
        """
        return {
            "description": "Sample features for testing water usage prediction",
            "features": {
                "TOTAL": 150.5,
                "Class_StFaucet": 25.3,
                "Class_StToilet": 45.7,
                "Class_StShower": 78.2,
                "Class_HEClothesWasher": 12.1,
                "Class_StDishWasher": 8.9,
                "usage_std": 15.2,
                "usage_variance": 231.4,
                "max_appliance_usage": 78.2,
                "active_appliances": 3,
                "usage_intensity": 0.65,
                "usage_concentration": 0.42,
                "bathroom_interaction": 0.78,
                "kitchen_interaction": 0.23,
                "anomaly_label": 0,
                "is_anomaly": 0
            },
            "note": "These are sample values. In production, use real sensor data."
        }


# Create global data service instance
data_service = DataService()
