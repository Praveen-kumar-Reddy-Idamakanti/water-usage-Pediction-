"""
Model Visualization Utility
Contains visualization functions for model analysis and comparison
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ModelVisualizer:
    """Comprehensive model visualization utilities"""
    
    def __init__(self, style: str = 'seaborn-v0_8', figsize: tuple = (12, 8)):
        """Initialize visualizer with style settings"""
        plt.style.use(style if style in plt.style.available else 'default')
        self.figsize = figsize
        self.colors = plt.cm.Set3(np.linspace(0, 1, 12))
    
    def plot_model_comparison(self, results: Dict[str, Dict[str, float]], 
                           metric: str = 'r2', save_path: Optional[str] = None) -> None:
        """
        Plot model comparison for a specific metric
        
        Args:
            results: Dictionary of model results
            metric: Metric to plot
            save_path: Path to save the plot
        """
        try:
            models = list(results.keys())
            values = [results[model].get(metric, 0) for model in models]
            
            fig, ax = plt.subplots(figsize=self.figsize)
            
            bars = ax.bar(models, values, color=self.colors[:len(models)])
            ax.set_title(f'Model Comparison - {metric.upper()}', fontsize=14, fontweight='bold')
            ax.set_ylabel(metric.upper(), fontsize=12)
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{value:.4f}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Model comparison plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error plotting model comparison: {e}")
    
    def plot_multi_metric_comparison(self, results: Dict[str, Dict[str, float]], 
                                  metrics: List[str] = ['r2', 'rmse', 'mae'],
                                  save_path: Optional[str] = None) -> None:
        """
        Plot multiple metrics comparison across models
        
        Args:
            results: Dictionary of model results
            metrics: List of metrics to plot
            save_path: Path to save the plot
        """
        try:
            n_metrics = len(metrics)
            fig, axes = plt.subplots(1, n_metrics, figsize=(5*n_metrics, 6))
            
            if n_metrics == 1:
                axes = [axes]
            
            models = list(results.keys())
            
            for i, metric in enumerate(metrics):
                values = [results[model].get(metric, 0) for model in models]
                
                bars = axes[i].bar(models, values, color=self.colors[:len(models)])
                axes[i].set_title(metric.upper(), fontsize=12, fontweight='bold')
                axes[i].set_ylabel(metric.upper())
                axes[i].tick_params(axis='x', rotation=45)
                
                # Add value labels
                for bar, value in zip(bars, values):
                    height = bar.get_height()
                    axes[i].text(bar.get_x() + bar.get_width()/2., height,
                               f'{value:.4f}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Multi-metric comparison plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error plotting multi-metric comparison: {e}")
    
    def plot_residuals(self, y_true: np.ndarray, y_pred: np.ndarray, 
                      model_name: str = "Model", save_path: Optional[str] = None) -> None:
        """
        Plot residual analysis
        
        Args:
            y_true: True values
            y_pred: Predicted values
            model_name: Name of the model
            save_path: Path to save the plot
        """
        try:
            residuals = y_true - y_pred
            
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle(f'Residual Analysis - {model_name}', fontsize=16, fontweight='bold')
            
            # Residuals vs Predicted
            axes[0, 0].scatter(y_pred, residuals, alpha=0.6, color=self.colors[0])
            axes[0, 0].axhline(y=0, color='red', linestyle='--')
            axes[0, 0].set_xlabel('Predicted Values')
            axes[0, 0].set_ylabel('Residuals')
            axes[0, 0].set_title('Residuals vs Predicted')
            
            # Q-Q plot
            from scipy import stats
            stats.probplot(residuals, dist="norm", plot=axes[0, 1])
            axes[0, 1].set_title('Q-Q Plot')
            
            # Histogram of residuals
            axes[1, 0].hist(residuals, bins=30, color=self.colors[1], alpha=0.7, edgecolor='black')
            axes[1, 0].set_xlabel('Residuals')
            axes[1, 0].set_ylabel('Frequency')
            axes[1, 0].set_title('Residuals Distribution')
            
            # Actual vs Predicted
            axes[1, 1].scatter(y_true, y_pred, alpha=0.6, color=self.colors[2])
            min_val = min(y_true.min(), y_pred.min())
            max_val = max(y_true.max(), y_pred.max())
            axes[1, 1].plot([min_val, max_val], [min_val, max_val], 'r--', lw=2)
            axes[1, 1].set_xlabel('Actual Values')
            axes[1, 1].set_ylabel('Predicted Values')
            axes[1, 1].set_title('Actual vs Predicted')
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Residual analysis plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error plotting residuals: {e}")
    
    def plot_learning_curves(self, train_scores: List[float], val_scores: List[float],
                           model_name: str = "Model", save_path: Optional[str] = None) -> None:
        """
        Plot learning curves
        
        Args:
            train_scores: Training scores
            val_scores: Validation scores
            model_name: Name of the model
            save_path: Path to save the plot
        """
        try:
            epochs = range(1, len(train_scores) + 1)
            
            fig, ax = plt.subplots(figsize=self.figsize)
            
            ax.plot(epochs, train_scores, 'b-', label='Training Score', marker='o', color=self.colors[0])
            ax.plot(epochs, val_scores, 'r-', label='Validation Score', marker='s', color=self.colors[1])
            
            ax.set_xlabel('Epoch')
            ax.set_ylabel('Score')
            ax.set_title(f'Learning Curves - {model_name}', fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Learning curves plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error plotting learning curves: {e}")
    
    def plot_feature_importance(self, feature_names: List[str], importance_values: np.ndarray,
                             model_name: str = "Model", top_n: int = 20,
                             save_path: Optional[str] = None) -> None:
        """
        Plot feature importance
        
        Args:
            feature_names: List of feature names
            importance_values: Array of importance values
            model_name: Name of the model
            top_n: Number of top features to show
            save_path: Path to save the plot
        """
        try:
            # Create DataFrame and sort
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': importance_values
            }).sort_values('importance', ascending=True).tail(top_n)
            
            fig, ax = plt.subplots(figsize=(10, max(6, top_n // 3)))
            
            bars = ax.barh(importance_df['feature'], importance_df['importance'], 
                          color=self.colors[2])
            ax.set_xlabel('Importance')
            ax.set_title(f'Top {top_n} Feature Importance - {model_name}', 
                        fontsize=14, fontweight='bold')
            
            # Add value labels
            for bar, value in zip(bars, importance_df['importance']):
                width = bar.get_width()
                ax.text(width, bar.get_y() + bar.get_height()/2.,
                       f'{value:.4f}', ha='left', va='center')
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Feature importance plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error plotting feature importance: {e}")
    
    def plot_prediction_distribution(self, y_true: np.ndarray, y_pred: np.ndarray,
                                  model_name: str = "Model", save_path: Optional[str] = None) -> None:
        """
        Plot distribution of actual vs predicted values
        
        Args:
            y_true: True values
            y_pred: Predicted values
            model_name: Name of the model
            save_path: Path to save the plot
        """
        try:
            fig, ax = plt.subplots(figsize=self.figsize)
            
            # Plot distributions
            ax.hist(y_true, bins=50, alpha=0.7, label='Actual', color=self.colors[0], density=True)
            ax.hist(y_pred, bins=50, alpha=0.7, label='Predicted', color=self.colors[1], density=True)
            
            ax.set_xlabel('Values')
            ax.set_ylabel('Density')
            ax.set_title(f'Prediction Distribution - {model_name}', fontsize=14, fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Prediction distribution plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error plotting prediction distribution: {e}")
