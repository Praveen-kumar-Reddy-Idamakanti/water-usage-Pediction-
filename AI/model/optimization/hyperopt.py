"""
Hyperparameter Optimization
Day 5-6: Hyperparameter Optimization Implementation
"""

import optuna
import pandas as pd
import numpy as np
from sklearn.model_selection import cross_val_score, TimeSeriesSplit
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.linear_model import Ridge, Lasso, ElasticNet
from sklearn.ensemble import GradientBoostingRegressor
import logging
import time
import joblib
import os
import json
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

class HyperparameterOptimizer:
    """
    Advanced hyperparameter optimization using Optuna
    Supports multiple algorithms with custom search spaces
    """
    
    def __init__(self, random_state: int = 42):
        """Initialize optimizer with random state"""
        self.random_state = random_state
        self.best_params = {}
        self.optimization_history = {}
        self.best_scores = {}
        
    def optimize_xgboost(self, X_train: np.ndarray, y_train: np.ndarray, 
                         n_trials: int = 100, cv_folds: int = 5) -> Dict[str, Any]:
        """
        Optimize XGBoost hyperparameters
        
        Args:
            X_train: Training features
            y_train: Training targets
            n_trials: Number of optimization trials
            cv_folds: Number of cross-validation folds
            
        Returns:
            Dictionary with optimization results
        """
        logger.info("Starting XGBoost hyperparameter optimization...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 50, 500),
                'max_depth': trial.suggest_int('max_depth', 3, 12),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'colsample_bylevel': trial.suggest_float('colsample_bylevel', 0.6, 1.0),
                'reg_alpha': trial.suggest_float('reg_alpha', 0.0, 10.0),
                'reg_lambda': trial.suggest_float('reg_lambda', 0.0, 10.0),
                'min_child_weight': trial.suggest_int('min_child_weight', 1, 10),
                'gamma': trial.suggest_float('gamma', 0.0, 5.0),
                'random_state': self.random_state,
                'n_jobs': -1
            }
            
            model = XGBRegressor(**params)
            
            # Use time series split for better validation
            tscv = TimeSeriesSplit(n_splits=cv_folds)
            scores = cross_val_score(model, X_train, y_train, cv=tscv, 
                                  scoring='neg_root_mean_squared_error', n_jobs=-1)
            
            return -scores.mean()  # Minimize RMSE
        
        study = optuna.create_study(direction='minimize', study_name='xgboost_optimization')
        study.optimize(objective, n_trials=n_trials)
        
        self.best_params['xgboost'] = study.best_params
        self.best_scores['xgboost'] = -study.best_value
        
        logger.info(f"XGBoost optimization completed. Best RMSE: {self.best_scores['xgboost']:.4f}")
        
        return {
            'best_params': study.best_params,
            'best_score': -study.best_value,
            'n_trials': len(study.trials),
            'study': study
        }
    
    def optimize_lightgbm(self, X_train: np.ndarray, y_train: np.ndarray, 
                         n_trials: int = 100, cv_folds: int = 5) -> Dict[str, Any]:
        """
        Optimize LightGBM hyperparameters
        
        Args:
            X_train: Training features
            y_train: Training targets
            n_trials: Number of optimization trials
            cv_folds: Number of cross-validation folds
            
        Returns:
            Dictionary with optimization results
        """
        logger.info("Starting LightGBM hyperparameter optimization...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 50, 500),
                'max_depth': trial.suggest_int('max_depth', 3, 12),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
                'num_leaves': trial.suggest_int('num_leaves', 20, 300),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'reg_alpha': trial.suggest_float('reg_alpha', 0.0, 10.0),
                'reg_lambda': trial.suggest_float('reg_lambda', 0.0, 10.0),
                'min_child_samples': trial.suggest_int('min_child_samples', 5, 100),
                'feature_fraction': trial.suggest_float('feature_fraction', 0.6, 1.0),
                'bagging_fraction': trial.suggest_float('bagging_fraction', 0.6, 1.0),
                'bagging_freq': trial.suggest_int('bagging_freq', 1, 10),
                'random_state': self.random_state,
                'n_jobs': -1,
                'verbose': -1
            }
            
            model = LGBMRegressor(**params)
            
            tscv = TimeSeriesSplit(n_splits=cv_folds)
            scores = cross_val_score(model, X_train, y_train, cv=tscv, 
                                  scoring='neg_root_mean_squared_error', n_jobs=-1)
            
            return -scores.mean()
        
        study = optuna.create_study(direction='minimize', study_name='lightgbm_optimization')
        study.optimize(objective, n_trials=n_trials)
        
        self.best_params['lightgbm'] = study.best_params
        self.best_scores['lightgbm'] = -study.best_value
        
        logger.info(f"LightGBM optimization completed. Best RMSE: {self.best_scores['lightgbm']:.4f}")
        
        return {
            'best_params': study.best_params,
            'best_score': -study.best_value,
            'n_trials': len(study.trials),
            'study': study
        }
    
    def optimize_random_forest(self, X_train: np.ndarray, y_train: np.ndarray, 
                              n_trials: int = 100, cv_folds: int = 5) -> Dict[str, Any]:
        """
        Optimize Random Forest hyperparameters
        
        Args:
            X_train: Training features
            y_train: Training targets
            n_trials: Number of optimization trials
            cv_folds: Number of cross-validation folds
            
        Returns:
            Dictionary with optimization results
        """
        logger.info("Starting Random Forest hyperparameter optimization...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 50, 500),
                'max_depth': trial.suggest_int('max_depth', 3, 20),
                'min_samples_split': trial.suggest_int('min_samples_split', 2, 20),
                'min_samples_leaf': trial.suggest_int('min_samples_leaf', 1, 20),
                'max_features': trial.suggest_categorical('max_features', ['sqrt', 'log2', None]),
                'bootstrap': trial.suggest_categorical('bootstrap', [True, False]),
                'random_state': self.random_state,
                'n_jobs': -1
            }
            
            model = RandomForestRegressor(**params)
            
            tscv = TimeSeriesSplit(n_splits=cv_folds)
            scores = cross_val_score(model, X_train, y_train, cv=tscv, 
                                  scoring='neg_root_mean_squared_error', n_jobs=-1)
            
            return -scores.mean()
        
        study = optuna.create_study(direction='minimize', study_name='random_forest_optimization')
        study.optimize(objective, n_trials=n_trials)
        
        self.best_params['random_forest'] = study.best_params
        self.best_scores['random_forest'] = -study.best_value
        
        logger.info(f"Random Forest optimization completed. Best RMSE: {self.best_scores['random_forest']:.4f}")
        
        return {
            'best_params': study.best_params,
            'best_score': -study.best_value,
            'n_trials': len(study.trials),
            'study': study
        }
    
    def optimize_neural_network(self, X_train: np.ndarray, y_train: np.ndarray, 
                              n_trials: int = 100, cv_folds: int = 3) -> Dict[str, Any]:
        """
        Optimize Neural Network hyperparameters
        
        Args:
            X_train: Training features
            y_train: Training targets
            n_trials: Number of optimization trials
            cv_folds: Number of cross-validation folds
            
        Returns:
            Dictionary with optimization results
        """
        logger.info("Starting Neural Network hyperparameter optimization...")
        
        def objective(trial):
            # Hidden layer configuration
            n_layers = trial.suggest_int('n_layers', 1, 3)
            layers = []
            for i in range(n_layers):
                layers.append(trial.suggest_int(f'layer_{i}_size', 50, 500))
            
            params = {
                'hidden_layer_sizes': tuple(layers),
                'activation': trial.suggest_categorical('activation', ['relu', 'tanh', 'logistic']),
                'solver': trial.suggest_categorical('solver', ['adam', 'sgd']),
                'alpha': trial.suggest_float('alpha', 1e-5, 1e-1, log=True),
                'learning_rate_init': trial.suggest_float('learning_rate_init', 1e-4, 1e-1, log=True),
                'batch_size': trial.suggest_categorical('batch_size', [32, 64, 128]),
                'max_iter': trial.suggest_int('max_iter', 200, 1000),
                'early_stopping': trial.suggest_categorical('early_stopping', [True, False]),
                'random_state': self.random_state
            }
            
            if params['solver'] == 'sgd':
                params['momentum'] = trial.suggest_float('momentum', 0.1, 0.9)
            
            model = MLPRegressor(**params)
            
            tscv = TimeSeriesSplit(n_splits=cv_folds)
            scores = cross_val_score(model, X_train, y_train, cv=tscv, 
                                  scoring='neg_root_mean_squared_error', n_jobs=-1)
            
            return -scores.mean()
        
        study = optuna.create_study(direction='minimize', study_name='neural_network_optimization')
        study.optimize(objective, n_trials=n_trials)
        
        self.best_params['neural_network'] = study.best_params
        self.best_scores['neural_network'] = -study.best_value
        
        logger.info(f"Neural Network optimization completed. Best RMSE: {self.best_scores['neural_network']:.4f}")
        
        return {
            'best_params': study.best_params,
            'best_score': -study.best_value,
            'n_trials': len(study.trials),
            'study': study
        }
    
    def optimize_multiple_models(self, X_train: np.ndarray, y_train: np.ndarray,
                               models_to_optimize: list = None,
                               n_trials_per_model: int = 100) -> Dict[str, Any]:
        """
        Optimize multiple models sequentially
        
        Args:
            X_train: Training features
            y_train: Training targets
            models_to_optimize: List of models to optimize
            n_trials_per_model: Number of trials per model
            
        Returns:
            Dictionary with all optimization results
        """
        if models_to_optimize is None:
            models_to_optimize = ['xgboost', 'lightgbm', 'random_forest', 'neural_network']
        
        logger.info(f"Starting optimization for {len(models_to_optimize)} models...")
        
        optimization_functions = {
            'xgboost': self.optimize_xgboost,
            'lightgbm': self.optimize_lightgbm,
            'random_forest': self.optimize_random_forest,
            'neural_network': self.optimize_neural_network
        }
        
        all_results = {}
        
        for model_name in models_to_optimize:
            if model_name in optimization_functions:
                start_time = time.time()
                
                try:
                    result = optimization_functions[model_name](
                        X_train, y_train, n_trials=n_trials_per_model
                    )
                    result['optimization_time'] = time.time() - start_time
                    all_results[model_name] = result
                    
                    logger.info(f"{model_name} optimization completed in {result['optimization_time']:.2f}s")
                    
                except Exception as e:
                    logger.error(f"Error optimizing {model_name}: {e}")
                    all_results[model_name] = {'error': str(e)}
            else:
                logger.warning(f"Optimization function for {model_name} not found")
        
        return all_results
    
    def create_optimized_models(self, X_train: np.ndarray, y_train: np.ndarray) -> Dict[str, Any]:
        """
        Create models with optimized hyperparameters
        
        Args:
            X_train: Training features
            y_train: Training targets
            
        Returns:
            Dictionary with trained optimized models
        """
        logger.info("Creating models with optimized hyperparameters...")
        
        optimized_models = {}
        
        model_classes = {
            'xgboost': XGBRegressor,
            'lightgbm': LGBMRegressor,
            'random_forest': RandomForestRegressor,
            'neural_network': MLPRegressor
        }
        
        for model_name, params in self.best_params.items():
            if model_name in model_classes:
                try:
                    model = model_classes[model_name](**params)
                    model.fit(X_train, y_train)
                    optimized_models[model_name] = model
                    
                    logger.info(f"Created optimized {model_name} model")
                    
                except Exception as e:
                    logger.error(f"Error creating optimized {model_name}: {e}")
        
        return optimized_models
    
    def save_optimization_results(self, output_dir: str):
        """
        Save optimization results to files
        
        Args:
            output_dir: Directory to save results
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # Save best parameters
        params_path = os.path.join(output_dir, 'best_hyperparameters.json')
        with open(params_path, 'w') as f:
            json.dump(self.best_params, f, indent=2)
        
        # Save best scores
        scores_path = os.path.join(output_dir, 'optimization_scores.json')
        with open(scores_path, 'w') as f:
            json.dump(self.best_scores, f, indent=2)
        
        logger.info(f"Optimization results saved to {output_dir}")
    
    def plot_optimization_history(self, model_name: str, save_path: str = None):
        """
        Plot optimization history for a specific model
        
        Args:
            model_name: Name of the model
            save_path: Path to save the plot
        """
        try:
            import matplotlib.pyplot as plt
            import optuna.visualization as optuna_vis
            
            # Get the study (this would need to be stored during optimization)
            # For now, we'll create a simple plot of best scores
            if self.best_scores:
                models = list(self.best_scores.keys())
                scores = list(self.best_scores.values())
                
                plt.figure(figsize=(10, 6))
                bars = plt.bar(models, scores, color=plt.cm.Set3(np.linspace(0, 1, len(models))))
                
                plt.xlabel('Models')
                plt.ylabel('Best RMSE')
                plt.title('Hyperparameter Optimization Results')
                plt.xticks(rotation=45)
                
                # Add value labels
                for bar, score in zip(bars, scores):
                    height = bar.get_height()
                    plt.text(bar.get_x() + bar.get_width()/2., height,
                           f'{score:.4f}', ha='center', va='bottom')
                
                plt.tight_layout()
                
                if save_path:
                    plt.savefig(save_path, dpi=300, bbox_inches='tight')
                
                plt.show()
        
        except Exception as e:
            logger.error(f"Error plotting optimization history: {e}")
    
    def run_complete_optimization(self, X_train: np.ndarray, y_train: np.ndarray,
                                output_dir: str = "./optimization_results",
                                models_to_optimize: list = None,
                                n_trials_per_model: int = 100) -> Dict[str, Any]:
        """
        Run complete hyperparameter optimization pipeline
        
        Args:
            X_train: Training features
            y_train: Training targets
            output_dir: Output directory
            models_to_optimize: List of models to optimize
            n_trials_per_model: Number of trials per model
            
        Returns:
            Dictionary with complete optimization results
        """
        logger.info("Starting complete hyperparameter optimization pipeline...")
        
        start_time = time.time()
        
        # Optimize multiple models
        results = self.optimize_multiple_models(
            X_train, y_train, models_to_optimize, n_trials_per_model
        )
        
        # Create optimized models
        optimized_models = self.create_optimized_models(X_train, y_train)
        
        # Save results
        self.save_optimization_results(output_dir)
        
        # Save optimized models
        models_dir = os.path.join(output_dir, 'optimized_models')
        os.makedirs(models_dir, exist_ok=True)
        
        for model_name, model in optimized_models.items():
            model_path = os.path.join(models_dir, f"{model_name}_optimized.joblib")
            joblib.dump(model, model_path)
        
        # Create summary
        total_time = time.time() - start_time
        summary = {
            'total_optimization_time': total_time,
            'models_optimized': len(self.best_params),
            'best_model': min(self.best_scores.keys(), key=self.best_scores.get),
            'best_score': min(self.best_scores.values()),
            'all_best_params': self.best_params,
            'all_best_scores': self.best_scores,
            'optimized_models': list(optimized_models.keys())
        }
        
        # Save summary
        summary_path = os.path.join(output_dir, 'optimization_summary.json')
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        logger.info(f"Complete optimization finished in {total_time:.2f}s")
        logger.info(f"Best model: {summary['best_model']} with RMSE: {summary['best_score']:.4f}")
        
        return summary


# Main execution function
def main():
    """Main function to run hyperparameter optimization"""
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Load data (placeholder - would use actual data loading)
    # X_train, y_train = load_training_data()
    
    # Initialize optimizer
    optimizer = HyperparameterOptimizer(random_state=42)
    
    # For demonstration, create dummy data
    X_train = np.random.random((1000, 51))  # 51 features from Phase 3
    y_train = np.random.random(1000) * 5  # Random target
    
    # Run optimization
    results = optimizer.run_complete_optimization(
        X_train, y_train,
        models_to_optimize=['xgboost', 'lightgbm'],
        n_trials_per_model=50  # Reduced for demo
    )
    
    print("✅ Hyperparameter optimization completed!")
    print(f"🏆 Best model: {results['best_model']}")
    print(f"📊 Best RMSE: {results['best_score']:.4f}")
    print(f"⏱️ Total time: {results['total_optimization_time']:.2f}s")


if __name__ == "__main__":
    main()
