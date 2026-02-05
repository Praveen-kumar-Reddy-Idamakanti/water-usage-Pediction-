"""
Model Metrics Utility
Contains model evaluation metrics and comparison utilities
"""

import numpy as np
import pandas as pd
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error, mean_absolute_percentage_error
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class ModelMetrics:
    """Comprehensive model evaluation metrics"""
    
    @staticmethod
    def calculate_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """
        Calculate comprehensive regression metrics
        
        Args:
            y_true: True values
            y_pred: Predicted values
            
        Returns:
            Dictionary of metrics
        """
        try:
            metrics = {
                'r2': r2_score(y_true, y_pred),
                'rmse': np.sqrt(mean_squared_error(y_true, y_pred)),
                'mse': mean_squared_error(y_true, y_pred),
                'mae': mean_absolute_error(y_true, y_pred),
                'mape': mean_absolute_percentage_error(y_true, y_pred),
                'max_error': np.max(np.abs(y_true - y_pred)),
                'mean_error': np.mean(y_true - y_pred)
            }
            
            # Additional metrics for non-zero predictions
            non_zero_mask = y_true > 0
            if np.any(non_zero_mask):
                metrics['r2_nonzero'] = r2_score(y_true[non_zero_mask], y_pred[non_zero_mask])
                metrics['rmse_nonzero'] = np.sqrt(mean_squared_error(y_true[non_zero_mask], y_pred[non_zero_mask]))
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating metrics: {e}")
            return {}
    
    @staticmethod
    def compare_models(results: Dict[str, Dict[str, float]], metric: str = 'r2') -> pd.DataFrame:
        """
        Compare multiple models based on a specific metric
        
        Args:
            results: Dictionary of model results
            metric: Metric to compare by
            
        Returns:
            DataFrame with model comparison
        """
        try:
            comparison_data = []
            
            for model_name, model_results in results.items():
                if metric in model_results:
                    comparison_data.append({
                        'Model': model_name,
                        'Metric': metric,
                        'Value': model_results[metric]
                    })
            
            df = pd.DataFrame(comparison_data)
            df = df.sort_values('Value', ascending=(metric == 'rmse' or metric == 'mse'))
            
            return df
            
        except Exception as e:
            logger.error(f"Error comparing models: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def create_model_ranking(results: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
        """
        Create comprehensive model ranking
        
        Args:
            results: Dictionary of model results
            
        Returns:
            DataFrame with model rankings
        """
        try:
            ranking_data = []
            
            for model_name, model_results in results.items():
                row = {'Model': model_name}
                
                # Handle nested structure (validation_metrics, test_metrics)
                if 'validation_metrics' in model_results:
                    row.update({f"val_{k}": v for k, v in model_results['validation_metrics'].items()})
                    row['r2'] = model_results['validation_metrics'].get('r2', 0)
                    row['rmse'] = model_results['validation_metrics'].get('rmse', 0)
                    row['mae'] = model_results['validation_metrics'].get('mae', 0)
                
                if 'test_metrics' in model_results:
                    row.update({f"test_{k}": v for k, v in model_results['test_metrics'].items()})
                
                # Add other top-level fields
                for key, value in model_results.items():
                    if key not in ['validation_metrics', 'test_metrics', 'model']:
                        row[key] = value
                
                ranking_data.append(row)
            
            df = pd.DataFrame(ranking_data)
            
            # Add rank columns for key metrics
            key_metrics = ['r2', 'rmse', 'mae']
            for metric in key_metrics:
                if metric in df.columns:
                    ascending = metric in ['rmse', 'mse', 'mae']
                    df[f'{metric}_rank'] = df[metric].rank(ascending=ascending)
            
            # Calculate overall score (weighted average of ranks)
            rank_columns = [col for col in df.columns if col.endswith('_rank')]
            if rank_columns:
                df['overall_score'] = df[rank_columns].mean(axis=1)
                df = df.sort_values('overall_score')
            
            return df
            
        except Exception as e:
            logger.error(f"Error creating ranking: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def calculate_improvement(baseline_metrics: Dict[str, float], 
                           new_metrics: Dict[str, float]) -> Dict[str, float]:
        """
        Calculate improvement metrics between baseline and new model
        
        Args:
            baseline_metrics: Baseline model metrics
            new_metrics: New model metrics
            
        Returns:
            Dictionary with improvement percentages
        """
        try:
            improvements = {}
            
            for metric in baseline_metrics:
                if metric in new_metrics:
                    baseline_val = baseline_metrics[metric]
                    new_val = new_metrics[metric]
                    
                    if baseline_val != 0:
                        if metric in ['r2']:  # Higher is better
                            improvement = ((new_val - baseline_val) / baseline_val) * 100
                        else:  # Lower is better (error metrics)
                            improvement = ((baseline_val - new_val) / baseline_val) * 100
                        
                        improvements[metric] = improvement
            
            return improvements
            
        except Exception as e:
            logger.error(f"Error calculating improvements: {e}")
            return {}
    
    @staticmethod
    def statistical_significance_test(y_true: np.ndarray, y_pred1: np.ndarray, y_pred2: np.ndarray) -> Dict[str, float]:
        """
        Perform statistical significance test between two models
        
        Args:
            y_true: True values
            y_pred1: First model predictions
            y_pred2: Second model predictions
            
        Returns:
            Dictionary with test results
        """
        try:
            from scipy import stats
            
            # Calculate errors
            errors1 = np.abs(y_true - y_pred1)
            errors2 = np.abs(y_true - y_pred2)
            
            # Paired t-test
            t_stat, p_value = stats.ttest_rel(errors1, errors2)
            
            # Wilcoxon signed-rank test (non-parametric)
            w_stat, w_p_value = stats.wilcoxon(errors1, errors2)
            
            results = {
                't_statistic': t_stat,
                't_p_value': p_value,
                'wilcoxon_statistic': w_stat,
                'wilcoxon_p_value': w_p_value,
                'significant_difference': p_value < 0.05
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error in significance test: {e}")
            return {}
