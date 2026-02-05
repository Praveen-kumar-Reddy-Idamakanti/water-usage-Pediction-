"""
SHAP Analysis Module
Day 7-8: Model Interpretability Implementation
"""

import shap
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List, Optional, Tuple
import logging
import joblib
import os
import json

logger = logging.getLogger(__name__)

class ModelInterpreter:
    """
    Comprehensive model interpretability using SHAP
    Provides detailed analysis of model decisions and feature importance
    """
    
    def __init__(self, model, X_train: pd.DataFrame, feature_names: List[str] = None):
        """
        Initialize model interpreter
        
        Args:
            model: Trained model to interpret
            X_train: Training data for SHAP values calculation
            feature_names: List of feature names (optional)
        """
        self.model = model
        self.X_train = X_train
        self.feature_names = feature_names or list(X_train.columns)
        self.explainer = None
        self.shap_values = None
        
        # Initialize appropriate SHAP explainer
        self._initialize_explainer()
    
    def _initialize_explainer(self):
        """Initialize appropriate SHAP explainer based on model type"""
        try:
            model_name = type(self.model).__name__.lower()
            
            if 'xgboost' in model_name or 'randomforest' in model_name or 'gradientboosting' in model_name:
                self.explainer = shap.TreeExplainer(self.model)
                logger.info("Using TreeExplainer for tree-based model")
            
            elif 'linear' in model_name or 'ridge' in model_name or 'lasso' in model_name:
                self.explainer = shap.LinearExplainer(self.model, self.X_train)
                logger.info("Using LinearExplainer for linear model")
            
            elif 'mlp' in model_name or 'neural' in model_name:
                # Use KernelExplainer for neural networks (slower but more general)
                self.explainer = shap.KernelExplainer(self.model.predict, self.X_train[:100])
                logger.info("Using KernelExplainer for neural network")
            
            else:
                # Default to KernelExplainer for unknown model types
                self.explainer = shap.KernelExplainer(self.model.predict, self.X_train[:100])
                logger.info("Using KernelExplainer as default")
        
        except Exception as e:
            logger.error(f"Error initializing explainer: {e}")
            raise
    
    def calculate_shap_values(self, X_sample: pd.DataFrame = None, max_samples: int = 1000) -> np.ndarray:
        """
        Calculate SHAP values for interpretation
        
        Args:
            X_sample: Sample data to calculate SHAP values for
            max_samples: Maximum number of samples to use
            
        Returns:
            SHAP values array
        """
        try:
            if X_sample is None:
                X_sample = self.X_train
            
            # Limit sample size for computation efficiency
            if len(X_sample) > max_samples:
                X_sample = X_sample.sample(n=max_samples, random_state=42)
            
            logger.info(f"Calculating SHAP values for {len(X_sample)} samples...")
            
            # Calculate SHAP values
            self.shap_values = self.explainer.shap_values(X_sample)
            
            # Ensure shap_values is 2D
            if len(self.shap_values.shape) == 1:
                self.shap_values = self.shap_values.reshape(1, -1)
            
            logger.info(f"SHAP values calculated with shape: {self.shap_values.shape}")
            
            return self.shap_values
            
        except Exception as e:
            logger.error(f"Error calculating SHAP values: {e}")
            raise
    
    def plot_feature_importance(self, plot_type: str = 'bar', max_features: int = 20, 
                              save_path: str = None) -> None:
        """
        Plot feature importance using SHAP values
        
        Args:
            plot_type: Type of plot ('bar', 'beeswarm', 'violin')
            max_features: Maximum number of features to show
            save_path: Path to save the plot
        """
        try:
            if self.shap_values is None:
                self.calculate_shap_values()
            
            # Create feature importance plot
            plt.figure(figsize=(12, 8))
            
            if plot_type == 'bar':
                shap.summary_plot(self.shap_values, self.X_train, plot_type="bar", 
                                max_display=max_features, show=False)
            elif plot_type == 'beeswarm':
                shap.summary_plot(self.shap_values, self.X_train, plot_type="beeswarm", 
                                max_display=max_features, show=False)
            elif plot_type == 'violin':
                # Create violin plot manually for better control
                feature_importance = np.abs(self.shap_values).mean(0)
                feature_names = self.feature_names
                
                # Get top features
                top_indices = np.argsort(feature_importance)[-max_features:]
                top_importance = feature_importance[top_indices]
                top_names = [feature_names[i] for i in top_indices]
                
                # Create violin plot data
                plot_data = []
                for i, feature_idx in enumerate(top_indices):
                    for val in self.shap_values[:, feature_idx]:
                        plot_data.append([top_names[i], val])
                
                df_plot = pd.DataFrame(plot_data, columns=['Feature', 'SHAP Value'])
                
                sns.violinplot(data=df_plot, x='SHAP Value', y='Feature', orient='h')
                plt.title(f'SHAP Values - Top {max_features} Features')
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Feature importance plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error plotting feature importance: {e}")
    
    def plot_waterfall(self, instance_idx: int = 0, max_display: int = 15, 
                      save_path: str = None) -> None:
        """
        Create waterfall plot for a specific instance
        
        Args:
            instance_idx: Index of the instance to explain
            max_display: Maximum number of features to display
            save_path: Path to save the plot
        """
        try:
            if self.shap_values is None:
                self.calculate_shap_values()
            
            # Ensure instance index is valid
            if instance_idx >= len(self.shap_values):
                instance_idx = 0
            
            # Get instance data
            if isinstance(self.X_train, pd.DataFrame):
                instance_data = self.X_train.iloc[instance_idx]
            else:
                instance_data = self.X_train[instance_idx]
            
            # Create waterfall plot
            shap.waterfall_plot(
                shap.Explanation(
                    values=self.shap_values[instance_idx],
                    base_values=self.explainer.expected_value,
                    data=instance_data,
                    feature_names=self.feature_names
                ),
                max_display=max_display,
                show=False
            )
            
            plt.title(f'Waterfall Plot - Instance {instance_idx}')
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Waterfall plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error creating waterfall plot: {e}")
    
    def plot_force_plot(self, instance_idx: int = 0, save_path: str = None) -> None:
        """
        Create force plot for a specific instance
        
        Args:
            instance_idx: Index of the instance to explain
            save_path: Path to save the plot
        """
        try:
            if self.shap_values is None:
                self.calculate_shap_values()
            
            # Ensure instance index is valid
            if instance_idx >= len(self.shap_values):
                instance_idx = 0
            
            # Get instance data
            if isinstance(self.X_train, pd.DataFrame):
                instance_data = self.X_train.iloc[instance_idx]
            else:
                instance_data = self.X_train[instance_idx]
            
            # Create force plot
            shap.force_plot(
                self.explainer.expected_value,
                self.shap_values[instance_idx],
                instance_data,
                feature_names=self.feature_names,
                matplotlib=True,
                show=False
            )
            
            plt.title(f'Force Plot - Instance {instance_idx}')
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path, dpi=300, bbox_inches='tight')
                logger.info(f"Force plot saved to {save_path}")
            
            plt.show()
            
        except Exception as e:
            logger.error(f"Error creating force plot: {e}")
    
    def analyze_feature_interactions(self, top_n: int = 10, save_path: str = None) -> pd.DataFrame:
        """
        Analyze feature interactions using SHAP interaction values
        
        Args:
            top_n: Number of top interactions to analyze
            save_path: Path to save the results
            
        Returns:
            DataFrame with interaction analysis
        """
        try:
            if self.shap_values is None:
                self.calculate_shap_values()
            
            logger.info("Calculating SHAP interaction values...")
            
            # Calculate interaction values (only for tree-based models)
            if hasattr(self.explainer, 'shap_interaction_values'):
                interaction_values = self.explainer.shap_interaction_values(self.X_train[:100])
                
                # Calculate mean absolute interaction values
                mean_interactions = np.abs(interaction_values).mean(axis=0)
                
                # Get top interactions
                interaction_pairs = []
                interaction_strengths = []
                
                for i in range(len(self.feature_names)):
                    for j in range(i+1, len(self.feature_names)):
                        interaction_pairs.append((self.feature_names[i], self.feature_names[j]))
                        interaction_strengths.append(mean_interactions[i, j])
                
                # Create DataFrame and sort
                interaction_df = pd.DataFrame({
                    'Feature1': [pair[0] for pair in interaction_pairs],
                    'Feature2': [pair[1] for pair in interaction_pairs],
                    'Interaction_Strength': interaction_strengths
                }).sort_values('Interaction_Strength', ascending=False)
                
                # Plot top interactions
                top_interactions = interaction_df.head(top_n)
                
                plt.figure(figsize=(12, 8))
                plt.barh(range(len(top_interactions)), top_interactions['Interaction_Strength'])
                plt.yticks(range(len(top_interactions)), 
                           [f"{row['Feature1']} - {row['Feature2']}" for _, row in top_interactions.iterrows()])
                plt.xlabel('Mean Absolute Interaction Strength')
                plt.title(f'Top {top_n} Feature Interactions')
                plt.tight_layout()
                
                if save_path:
                    plt.savefig(save_path, dpi=300, bbox_inches='tight')
                    interaction_df.to_csv(save_path.replace('.png', '.csv'), index=False)
                
                plt.show()
                
                return interaction_df
            
            else:
                logger.warning("Interaction values not available for this model type")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error analyzing feature interactions: {e}")
            return pd.DataFrame()
    
    def create_explanation_summary(self, instance_idx: int = 0, save_dir: str = None) -> Dict[str, Any]:
        """
        Create comprehensive explanation summary for an instance
        
        Args:
            instance_idx: Index of the instance to explain
            save_dir: Directory to save plots
            
        Returns:
            Dictionary with explanation summary
        """
        try:
            if self.shap_values is None:
                self.calculate_shap_values()
            
            # Ensure instance index is valid
            if instance_idx >= len(self.shap_values):
                instance_idx = 0
            
            # Get instance data
            if isinstance(self.X_train, pd.DataFrame):
                instance_data = self.X_train.iloc[instance_idx]
            else:
                instance_data = self.X_train[instance_idx]
            
            # Calculate explanation components
            base_value = self.explainer.expected_value
            shap_values = self.shap_values[instance_idx]
            prediction = base_value + shap_values.sum()
            
            # Get top contributing features
            feature_contributions = list(zip(self.feature_names, shap_values))
            feature_contributions.sort(key=lambda x: abs(x[1]), reverse=True)
            
            # Create summary
            summary = {
                'instance_idx': instance_idx,
                'base_value': base_value,
                'prediction': prediction,
                'top_positive_contributors': [
                    {'feature': feat, 'contribution': val} 
                    for feat, val in feature_contributions[:10] if val > 0
                ],
                'top_negative_contributors': [
                    {'feature': feat, 'contribution': val} 
                    for feat, val in feature_contributions[:10] if val < 0
                ],
                'feature_contributions': feature_contributions
            }
            
            # Save plots if directory provided
            if save_dir:
                os.makedirs(save_dir, exist_ok=True)
                
                # Save waterfall plot
                self.plot_waterfall(instance_idx, save_path=os.path.join(save_dir, f'waterfall_{instance_idx}.png'))
                
                # Save force plot
                self.plot_force_plot(instance_idx, save_path=os.path.join(save_dir, f'force_{instance_idx}.png'))
                
                # Save summary
                with open(os.path.join(save_dir, f'explanation_summary_{instance_idx}.json'), 'w') as f:
                    json.dump(summary, f, indent=2, default=str)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error creating explanation summary: {e}")
            return {}
    
    def compare_models_shap(self, models: Dict[str, Any], X_sample: pd.DataFrame = None,
                           save_dir: str = None) -> Dict[str, Any]:
        """
        Compare SHAP explanations across multiple models
        
        Args:
            models: Dictionary of models to compare
            X_sample: Sample data for comparison
            save_dir: Directory to save results
            
        Returns:
            Dictionary with comparison results
        """
        try:
            if X_sample is None:
                X_sample = self.X_train.sample(n=100, random_state=42)
            
            comparison_results = {}
            
            for model_name, model in models.items():
                logger.info(f"Analyzing {model_name} with SHAP...")
                
                # Create interpreter for this model
                interpreter = ModelInterpreter(model, X_sample, self.feature_names)
                interpreter.calculate_shap_values(X_sample)
                
                # Calculate feature importance
                feature_importance = np.abs(interpreter.shap_values).mean(0)
                
                comparison_results[model_name] = {
                    'feature_importance': dict(zip(interpreter.feature_names, feature_importance)),
                    'shap_values': interpreter.shap_values
                }
            
            # Create comparison plot
            if len(comparison_results) > 1:
                plt.figure(figsize=(15, 10))
                
                # Get all unique features
                all_features = set()
                for result in comparison_results.values():
                    all_features.update(result['feature_importance'].keys())
                
                all_features = list(all_features)[:20]  # Top 20 features
                
                # Create comparison DataFrame
                comparison_df = pd.DataFrame()
                for model_name, result in comparison_results.items():
                    importance_scores = [result['feature_importance'].get(feat, 0) for feat in all_features]
                    comparison_df[model_name] = importance_scores
                
                comparison_df.index = all_features
                
                # Plot comparison
                comparison_df.plot(kind='bar', figsize=(15, 8))
                plt.title('Feature Importance Comparison Across Models')
                plt.xlabel('Features')
                plt.ylabel('Mean |SHAP Value|')
                plt.xticks(rotation=45)
                plt.legend(title='Models')
                plt.tight_layout()
                
                if save_dir:
                    os.makedirs(save_dir, exist_ok=True)
                    plt.savefig(os.path.join(save_dir, 'model_comparison_shap.png'), dpi=300, bbox_inches='tight')
                    comparison_df.to_csv(os.path.join(save_dir, 'shap_comparison.csv'))
                
                plt.show()
            
            return comparison_results
            
        except Exception as e:
            logger.error(f"Error comparing models with SHAP: {e}")
            return {}
    
    def save_interpretability_results(self, output_dir: str):
        """
        Save all interpretability results
        
        Args:
            output_dir: Directory to save results
        """
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # Save SHAP values
            if self.shap_values is not None:
                shap_path = os.path.join(output_dir, 'shap_values.npy')
                np.save(shap_path, self.shap_values)
            
            # Save feature importance
            if self.shap_values is not None:
                feature_importance = np.abs(self.shap_values).mean(0)
                importance_df = pd.DataFrame({
                    'feature': self.feature_names,
                    'importance': feature_importance
                }).sort_values('importance', ascending=False)
                
                importance_path = os.path.join(output_dir, 'feature_importance.csv')
                importance_df.to_csv(importance_path, index=False)
            
            logger.info(f"Interpretability results saved to {output_dir}")
            
        except Exception as e:
            logger.error(f"Error saving interpretability results: {e}")


# Main execution function
def main():
    """Main function to demonstrate SHAP analysis"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # For demonstration, create a simple model and data
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.datasets import make_regression
    
    # Create sample data
    X, y = make_regression(n_samples=1000, n_features=20, noise=0.1, random_state=42)
    feature_names = [f'feature_{i}' for i in range(20)]
    X_df = pd.DataFrame(X, columns=feature_names)
    
    # Train a simple model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_df, y)
    
    # Create interpreter
    interpreter = ModelInterpreter(model, X_df, feature_names)
    
    # Calculate SHAP values
    interpreter.calculate_shap_values()
    
    # Create plots
    interpreter.plot_feature_importance(plot_type='bar')
    interpreter.plot_waterfall(instance_idx=0)
    interpreter.plot_force_plot(instance_idx=0)
    
    # Create explanation summary
    summary = interpreter.create_explanation_summary(instance_idx=0)
    
    print("✅ SHAP analysis completed!")
    print(f"📊 Base value: {summary['base_value']:.4f}")
    print(f"🎯 Prediction: {summary['prediction']:.4f}")
    print(f"🔍 Top positive contributor: {summary['top_positive_contributors'][0]['feature']}")
    print(f"🔻 Top negative contributor: {summary['top_negative_contributors'][0]['feature']}")


if __name__ == "__main__":
    main()
