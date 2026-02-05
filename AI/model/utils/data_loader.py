"""
Data Loader Utility
Loads and prepares data for model development
"""

import pandas as pd
import numpy as np
import os
import json
from typing import Tuple, Dict, Any
import logging

logger = logging.getLogger(__name__)

def load_phase2_data(data_path: str = "../../project/Water-Usage-Dataset/processed/datasets") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Load Phase 2 processed datasets
    
    Args:
        data_path: Path to the processed datasets
        
    Returns:
        Tuple of (train_df, val_df, test_df)
    """
    logger.info("Loading Phase 2 processed datasets...")
    
    try:
        # Use the relative path directly
        logger.info(f"Loading data from: {data_path}")
        
        # Load datasets
        train_df = pd.read_csv(os.path.join(data_path, "Trainset_phase2_simple.csv"))
        val_df = pd.read_csv(os.path.join(data_path, "Validationset_phase2_simple.csv"))
        test_df = pd.read_csv(os.path.join(data_path, "Testset_phase2_simple.csv"))
        
        logger.info(f"Loaded datasets - Train: {train_df.shape}, Val: {val_df.shape}, Test: {test_df.shape}")
        
        return train_df, val_df, test_df
        
    except Exception as e:
        logger.error(f"Error loading datasets: {e}")
        raise

def load_production_features(model_path: str = "../../project/Water-Usage-Dataset/processed/models") -> list:
    """
    Load selected features from production pipeline
    
    Args:
        model_path: Path to the production models
        
    Returns:
        List of selected feature names
    """
    logger.info("Loading production features...")
    
    try:
        with open(os.path.join(model_path, "selected_features.json"), 'r') as f:
            features_data = json.load(f)
        
        selected_features = features_data['features']
        logger.info(f"Loaded {len(selected_features)} selected features")
        
        return selected_features
        
    except Exception as e:
        logger.error(f"Error loading features: {e}")
        raise

def prepare_model_data(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame, 
                       selected_features: list, target_col: str = 'TOTAL') -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Prepare data for model training
    
    Args:
        train_df: Training dataframe
        val_df: Validation dataframe
        test_df: Test dataframe
        selected_features: List of selected features
        target_col: Target column name
        
    Returns:
        Tuple of (X_train, y_train, X_val, y_val, X_test, y_test)
    """
    logger.info("Preparing data for model training...")
    
    # Ensure all selected features exist in dataframes
    available_features = [feat for feat in selected_features if feat in train_df.columns]
    
    if len(available_features) != len(selected_features):
        missing_features = set(selected_features) - set(available_features)
        logger.warning(f"Missing features: {missing_features}")
    
    # Prepare features and target
    X_train = train_df[available_features].fillna(0)
    y_train = train_df[target_col].fillna(0)
    
    X_val = val_df[available_features].fillna(0)
    y_val = val_df[target_col].fillna(0)
    
    X_test = test_df[available_features].fillna(0)
    y_test = test_df[target_col].fillna(0)
    
    logger.info(f"Data prepared - Features: {len(available_features)}, Train samples: {len(X_train)}")
    
    return X_train, y_train, X_val, y_val, X_test, y_test

def validate_data_quality(df: pd.DataFrame, name: str = "dataset") -> Dict[str, Any]:
    """
    Validate data quality and return statistics
    
    Args:
        df: Dataframe to validate
        name: Name of the dataset
        
    Returns:
        Dictionary with data quality statistics
    """
    logger.info(f"Validating data quality for {name}...")
    
    quality_stats = {
        'name': name,
        'shape': df.shape,
        'missing_values': df.isnull().sum().sum(),
        'missing_percentage': (df.isnull().sum().sum() / df.size) * 100,
        'duplicate_rows': df.duplicated().sum(),
        'zero_values': (df == 0).sum().sum(),
        'zero_percentage': ((df == 0).sum().sum() / df.size) * 100,
        'numeric_columns': len(df.select_dtypes(include=[np.number]).columns),
        'categorical_columns': len(df.select_dtypes(include=['object', 'category']).columns)
    }
    
    # Target variable statistics if 'TOTAL' exists
    if 'TOTAL' in df.columns:
        target_data = df[df['TOTAL'] > 0]['TOTAL']
        quality_stats['target_stats'] = {
            'mean': target_data.mean(),
            'std': target_data.std(),
            'min': target_data.min(),
            'max': target_data.max(),
            'non_zero_count': len(target_data),
            'non_zero_percentage': (len(target_data) / len(df)) * 100
        }
    
    logger.info(f"Data quality validation completed for {name}")
    
    return quality_stats
