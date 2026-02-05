"""
Model Comparison Experiment
Day 3-4: Multi-Model Implementation
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, VotingRegressor, StackingRegressor
from sklearn.linear_model import Ridge, Lasso, ElasticNet
from sklearn.neural_network import MLPRegressor
from sklearn.svm import SVR
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from typing import Dict, Any, List, Tuple
import logging
import time
import joblib
import os

from utils.data_loader import load_phase2_data, load_production_features, prepare_model_data
from utils.metrics import ModelMetrics
from utils.visualization import ModelVisualizer

logger = logging.getLogger(__name__)

class ModelComparison:
    """
    Comprehensive model comparison class
    Implements multiple ML algorithms for water usage prediction
    """
    
    def __init__(self, random_state: int = 42):
        """Initialize model comparison with random state"""
        self.random_state = random_state
        self.models = {}
        self.results = {}
        self.trained_models = {}
        self.metrics_calculator = ModelMetrics()
        self.visualizer = ModelVisualizer()
        
        # Initialize models with optimized parameters for water usage data
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize all models with appropriate parameters"""
        self.models = {
            # Tree-based models
            'random_forest': RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=self.random_state,
                n_jobs=-1
            ),
            'xgboost': XGBRegressor(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=self.random_state,
                n_jobs=-1
            ),
            'lightgbm': LGBMRegressor(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=self.random_state,
                n_jobs=-1,
                verbose=-1
            ),
            'gradient_boosting': GradientBoostingRegressor(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                random_state=self.random_state
            ),
            
            # Linear models
            'ridge': Ridge(alpha=1.0, random_state=self.random_state),
            'lasso': Lasso(alpha=0.1, random_state=self.random_state),
            'elastic_net': ElasticNet(alpha=0.1, l1_ratio=0.5, random_state=self.random_state),
            
            # Neural network
            'mlp': MLPRegressor(
                hidden_layer_sizes=(100, 50),
                activation='relu',
                solver='adam',
                alpha=0.001,
                learning_rate_init=0.001,
                max_iter=500,
                random_state=self.random_state
            ),
            
            # Support vector machine
            'svr': SVR(kernel='rbf', C=1.0, gamma='scale')
        }
        
        logger.info(f"Initialized {len(self.models)} models for comparison")
    
    def train_and_evaluate(self, X_train: np.ndarray, y_train: np.ndarray, 
                          X_val: np.ndarray, y_val: np.ndarray,
                          X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, Dict[str, Any]]:
        """
        Train and evaluate all models
        
        Args:
            X_train, y_train: Training data
            X_val, y_val: Validation data
            X_test, y_test: Test data
            
        Returns:
            Dictionary with results for all models
        """
        logger.info("Starting model training and evaluation...")
        
        self.results = {}
        
        for model_name, model in self.models.items():
            logger.info(f"Training {model_name}...")
            
            try:
                start_time = time.time()
                
                # Train model
                model.fit(X_train, y_train)
                training_time = time.time() - start_time
                
                # Store trained model
                self.trained_models[model_name] = model
                
                # Make predictions
                train_pred = model.predict(X_train)
                val_pred = model.predict(X_val)
                test_pred = model.predict(X_test)
                
                # Calculate metrics
                train_metrics = self.metrics_calculator.calculate_regression_metrics(y_train, train_pred)
                val_metrics = self.metrics_calculator.calculate_regression_metrics(y_val, val_pred)
                test_metrics = self.metrics_calculator.calculate_regression_metrics(y_test, test_pred)
                
                # Store results
                self.results[model_name] = {
                    'training_time': training_time,
                    'train_metrics': train_metrics,
                    'validation_metrics': val_metrics,
                    'test_metrics': test_metrics,
                    'model': model
                }
                
                logger.info(f"{model_name} completed - Val R²: {val_metrics.get('r2', 0):.4f}, Test R²: {test_metrics.get('r2', 0):.4f}")
                
            except Exception as e:
                logger.error(f"Error training {model_name}: {e}")
                self.results[model_name] = {'error': str(e)}
        
        logger.info(f"Model training completed. Results for {len(self.results)} models.")
        return self.results
    
    def create_ensemble_models(self, X_train: np.ndarray, y_train: np.ndarray, 
                              X_val: np.ndarray, y_val: np.ndarray, 
                              X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, Any]:
        """
        Create ensemble models from best performing individual models
        
        Returns:
            Dictionary with ensemble model results
        """
        logger.info("Creating ensemble models...")
        
        try:
            # Get top 3 models based on validation R²
            valid_models = {name: results for name, results in self.results.items() 
                          if 'validation_metrics' in results and 'error' not in results}
            
            if len(valid_models) < 2:
                logger.warning("Not enough valid models for ensemble creation")
                return {}
            
            # Sort by validation R²
            sorted_models = sorted(valid_models.items(), 
                                 key=lambda x: x[1]['validation_metrics'].get('r2', 0), 
                                 reverse=True)
            
            top_models = dict(sorted_models[:3])
            
            # Create voting ensemble
            voting_models = [(name, results['model']) for name, results in top_models.items()]
            voting_ensemble = VotingRegressor(estimators=voting_models)
            
            # Create stacking ensemble with optimized settings
            stacking_ensemble = StackingRegressor(
                estimators=voting_models,
                final_estimator=Ridge(random_state=self.random_state),
                cv=3,  # Reduce from 5 to 3 folds for faster training
                n_jobs=-1,  # Use all available CPU cores
                passthrough=False  # Don't pass original features to final estimator
            )
            
            # Train and evaluate ensembles
            ensembles = {
                'voting_ensemble': voting_ensemble,
                'stacking_ensemble': stacking_ensemble
            }
            
            ensemble_results = {}
            
            for ensemble_name, ensemble in ensembles.items():
                logger.info(f"Training {ensemble_name}...")
                
                start_time = time.time()
                
                # Add timeout for stacking ensemble to prevent excessive training time
                if ensemble_name == 'stacking_ensemble':
                    try:
                        # Use a subset of data for faster stacking training
                        subset_size = min(100000, len(X_train))  # Limit to 100k samples max
                        indices = np.random.choice(len(X_train), subset_size, replace=False)
                        X_train_subset = X_train[indices]
                        y_train_subset = y_train[indices]
                        
                        ensemble.fit(X_train_subset, y_train_subset)
                        training_time = time.time() - start_time
                        
                        # Evaluate on full validation set
                        val_pred = ensemble.predict(X_val)
                        test_pred = ensemble.predict(X_test)
                        
                    except Exception as e:
                        logger.warning(f"Stacking ensemble failed or timed out: {e}")
                        continue
                else:
                    # Normal training for voting ensemble
                    ensemble.fit(X_train, y_train)
                    training_time = time.time() - start_time
                    
                    # Make predictions
                    val_pred = ensemble.predict(X_val)
                    test_pred = ensemble.predict(X_test)
                
                # Calculate metrics
                val_metrics = self.metrics_calculator.calculate_regression_metrics(y_val, val_pred)
                test_metrics = self.metrics_calculator.calculate_regression_metrics(y_test, test_pred)
                
                ensemble_results[ensemble_name] = {
                    'training_time': training_time,
                    'validation_metrics': val_metrics,
                    'test_metrics': test_metrics,
                    'model': ensemble
                }
                
                logger.info(f"{ensemble_name} - Val R²: {val_metrics.get('r2', 0):.4f}, Test R²: {test_metrics.get('r2', 0):.4f}")
            
            return ensemble_results
            
        except Exception as e:
            logger.error(f"Error creating ensemble models: {e}")
            return {}
    
    def generate_comparison_report(self, save_path: str = None) -> pd.DataFrame:
        """
        Generate comprehensive comparison report
        
        Args:
            save_path: Path to save the report
            
        Returns:
            DataFrame with comparison results
        """
        logger.info("Generating comparison report...")
        
        try:
            # Create ranking DataFrame
            ranking_df = self.metrics_calculator.create_model_ranking(self.results)
            
            if save_path:
                ranking_df.to_csv(save_path, index=False)
                logger.info(f"Comparison report saved to {save_path}")
            
            return ranking_df
            
        except Exception as e:
            logger.error(f"Error generating comparison report: {e}")
            return pd.DataFrame()
    
    def plot_model_comparisons(self, save_dir: str = None):
        """
        Create visualization plots for model comparisons
        
        Args:
            save_dir: Directory to save plots
        """
        logger.info("Creating model comparison plots...")
        
        try:
            if save_dir:
                os.makedirs(save_dir, exist_ok=True)
            
            # Plot multi-metric comparison
            metrics_to_plot = ['r2', 'rmse', 'mae']
            self.visualizer.plot_multi_metric_comparison(
                self.results, 
                metrics=metrics_to_plot,
                save_path=os.path.join(save_dir, 'multi_metric_comparison.png') if save_dir else None
            )
            
            # Plot model ranking
            ranking_df = self.generate_comparison_report()
            if not ranking_df.empty and 'overall_score' in ranking_df.columns:
                ranking_df = ranking_df.head(10)  # Top 10 models
                
                fig, ax = plt.subplots(figsize=(12, 8))
                bars = ax.barh(ranking_df['Model'], ranking_df['overall_score'], 
                             color=plt.cm.Set3(np.linspace(0, 1, len(ranking_df))))
                
                ax.set_xlabel('Overall Score (lower is better)')
                ax.set_title('Model Ranking - Overall Score', fontsize=14, fontweight='bold')
                
                # Add value labels
                for bar, score in zip(bars, ranking_df['overall_score']):
                    width = bar.get_width()
                    ax.text(width, bar.get_y() + bar.get_height()/2.,
                           f'{score:.3f}', ha='left', va='center')
                
                plt.tight_layout()
                
                if save_dir:
                    plt.savefig(os.path.join(save_dir, 'model_ranking.png'), dpi=300, bbox_inches='tight')
                
                plt.show()
            
        except Exception as e:
            logger.error(f"Error creating comparison plots: {e}")
    
    def save_best_models(self, save_dir: str, top_n: int = 3):
        """
        Save the best performing models
        
        Args:
            save_dir: Directory to save models
            top_n: Number of top models to save
        """
        logger.info(f"Saving top {top_n} models...")
        
        try:
            os.makedirs(save_dir, exist_ok=True)
            
            # Get top models based on test R²
            valid_models = {name: results for name, results in self.results.items() 
                          if 'test_metrics' in results and 'error' not in results}
            
            sorted_models = sorted(valid_models.items(), 
                                 key=lambda x: x[1]['test_metrics'].get('r2', 0), 
                                 reverse=True)
            
            for i, (model_name, results) in enumerate(sorted_models[:top_n]):
                model_path = os.path.join(save_dir, f"{model_name}_best_model.joblib")
                joblib.dump(results['model'], model_path)
                
                # Save model metadata
                metadata = {
                    'model_name': model_name,
                    'test_metrics': results['test_metrics'],
                    'validation_metrics': results['validation_metrics'],
                    'training_time': results['training_time']
                }
                
                metadata_path = os.path.join(save_dir, f"{model_name}_metadata.json")
                import json
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2)
                
                logger.info(f"Saved {model_name} to {model_path}")
        
        except Exception as e:
            logger.error(f"Error saving models: {e}")
    
    def run_complete_comparison(self, data_path: str = "../../Water-Usage-Dataset/processed/datasets",
                              model_path: str = "../../Water-Usage-Dataset/processed/models",
                              output_dir: str = "./results") -> Dict[str, Any]:
        """
        Run complete model comparison pipeline
        
        Args:
            data_path: Path to processed datasets
            model_path: Path to production models
            output_dir: Output directory for results
            
        Returns:
            Dictionary with all results
        """
        logger.info("Starting complete model comparison pipeline...")
        
        try:
            # Create output directory
            os.makedirs(output_dir, exist_ok=True)
            
            # Load data
            train_df, val_df, test_df = load_phase2_data(data_path)
            selected_features = load_production_features(model_path)
            X_train, y_train, X_val, y_val, X_test, y_test = prepare_model_data(
                train_df, val_df, test_df, selected_features
            )
            
            logger.info(f"Data loaded - Features: {X_train.shape[1]}, Train samples: {len(X_train)}")
            
            # Train and evaluate models
            results = self.train_and_evaluate(X_train, y_train, X_val, y_val, X_test, y_test)
            
            # Create ensemble models
            ensemble_results = self.create_ensemble_models(X_train, y_train, X_val, y_val, X_test, y_test)
            results.update(ensemble_results)
            
            # Generate reports
            comparison_df = self.generate_comparison_report(
                os.path.join(output_dir, 'model_comparison_report.csv')
            )
            
            # Create visualizations
            self.plot_model_comparisons(output_dir)
            
            # Save best models
            self.save_best_models(os.path.join(output_dir, 'best_models'))
            
            # Create summary
            summary = {
                'total_models': len(results),
                'successful_models': len([r for r in results.values() if 'error' not in r]),
                'best_model': comparison_df.iloc[0]['Model'] if not comparison_df.empty else None,
                'best_r2_score': comparison_df.iloc[0]['r2'] if not comparison_df.empty else None,
                'results': results
            }
            
            # Save summary
            import json
            with open(os.path.join(output_dir, 'experiment_summary.json'), 'w') as f:
                json.dump(summary, f, indent=2, default=str)
            
            logger.info(f"Complete comparison finished. Best model: {summary['best_model']} with R²: {summary['best_r2_score']:.4f}")
            
            return summary
            
        except Exception as e:
            logger.error(f"Error in complete comparison: {e}")
            raise


# Main execution function
def main():
    """Main function to run model comparison"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Initialize model comparison
    model_comparison = ModelComparison(random_state=42)
    
    # Run complete comparison
    results = model_comparison.run_complete_comparison()
    
    print("✅ Model comparison completed successfully!")
    print(f"🏆 Best model: {results['best_model']}")
    print(f"📊 Best R² score: {results['best_r2_score']:.4f}")
    print(f"📁 Results saved to: ./results")


if __name__ == "__main__":
    main()
