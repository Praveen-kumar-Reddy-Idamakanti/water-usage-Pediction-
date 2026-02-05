"""
Week 1-2 Model Development Sprint - Main Execution Script
Complete implementation of model comparison, hyperparameter optimization, and interpretability
"""

import os
import sys
import logging
import time
import json
import pandas as pd
import numpy as np
from datetime import datetime

# Add the model directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from experiments.model_comparison import ModelComparison
from optimization.hyperopt import HyperparameterOptimizer
from interpretability.shap_analysis import ModelInterpreter
from utils.data_loader import load_phase2_data, load_production_features, prepare_model_data, validate_data_quality
from utils.metrics import ModelMetrics
from utils.visualization import ModelVisualizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('week1_2_execution.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class Week1_2Sprint:
    """
    Complete Week 1-2 Model Development Sprint Implementation
    Orchestrates model comparison, optimization, and interpretability
    """
    
    def __init__(self, data_path: str = "../../project/Water-Usage-Dataset/processed/datasets",
                 model_path: str = "../../project/Water-Usage-Dataset/processed/models",
                 output_dir: str = "./week1_2_results"):
        """
        Initialize the sprint execution
        
        Args:
            data_path: Path to processed datasets
            model_path: Path to production models
            output_dir: Output directory for results
        """
        self.data_path = data_path
        self.model_path = model_path
        self.output_dir = output_dir
        self.results = {}
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize components
        self.model_comparison = ModelComparison(random_state=42)
        self.hyperparameter_optimizer = HyperparameterOptimizer(random_state=42)
        self.metrics_calculator = ModelMetrics()
        self.visualizer = ModelVisualizer()
        
        logger.info("Week 1-2 Sprint initialized")
    
    def run_data_validation(self) -> dict:
        """
        Validate data quality before modeling
        
        Returns:
            Dictionary with data quality results
        """
        logger.info("Step 1: Data Quality Validation")
        
        try:
            # Load datasets
            train_df, val_df, test_df = load_phase2_data(self.data_path)
            
            # Validate each dataset
            train_quality = validate_data_quality(train_df, "Training")
            val_quality = validate_data_quality(val_df, "Validation")
            test_quality = validate_data_quality(test_df, "Test")
            
            quality_results = {
                'train_quality': train_quality,
                'val_quality': val_quality,
                'test_quality': test_quality
            }
            
            # Save quality results
            quality_path = os.path.join(self.output_dir, 'data_quality_report.json')
            with open(quality_path, 'w') as f:
                json.dump(quality_results, f, indent=2, default=str)
            
            logger.info("Data quality validation completed")
            return quality_results
            
        except Exception as e:
            logger.error(f"Error in data validation: {e}")
            return {}
    
    def run_model_comparison(self) -> dict:
        """
        Run comprehensive model comparison
        
        Returns:
            Dictionary with model comparison results
        """
        logger.info("Step 2: Model Comparison")
        
        try:
            # Load and prepare data
            train_df, val_df, test_df = load_phase2_data(self.data_path)
            selected_features = load_production_features(self.model_path)
            X_train, y_train, X_val, y_val, X_test, y_test = prepare_model_data(
                train_df, val_df, test_df, selected_features
            )
            
            logger.info(f"Data prepared - Features: {X_train.shape[1]}, Train samples: {len(X_train)}")
            
            # Run model comparison
            comparison_results = self.model_comparison.run_complete_comparison(
                data_path=self.data_path,
                model_path=self.model_path,
                output_dir=os.path.join(self.output_dir, 'model_comparison')
            )
            
            self.results['model_comparison'] = comparison_results
            
            logger.info(f"Model comparison completed - Best model: {comparison_results['best_model']}")
            return comparison_results
            
        except Exception as e:
            logger.error(f"Error in model comparison: {e}")
            return {}
    
    def run_hyperparameter_optimization(self, X_train: np.ndarray, y_train: np.ndarray) -> dict:
        """
        Run hyperparameter optimization
        
        Args:
            X_train: Training features
            y_train: Training targets
            
        Returns:
            Dictionary with optimization results
        """
        logger.info("Step 3: Hyperparameter Optimization")
        
        try:
            # Run optimization for top models from comparison
            best_models = ['xgboost', 'lightgbm', 'random_forest']
            
            optimization_results = self.hyperparameter_optimizer.run_complete_optimization(
                X_train, y_train,
                output_dir=os.path.join(self.output_dir, 'hyperparameter_optimization'),
                models_to_optimize=best_models,
                n_trials_per_model=50  # Reduced for demo
            )
            
            self.results['hyperparameter_optimization'] = optimization_results
            
            logger.info(f"Hyperparameter optimization completed - Best model: {optimization_results['best_model']}")
            return optimization_results
            
        except Exception as e:
            logger.error(f"Error in hyperparameter optimization: {e}")
            return {}
    
    def run_model_interpretability(self, best_model, X_train: pd.DataFrame) -> dict:
        """
        Run model interpretability analysis
        
        Args:
            best_model: Best performing model
            X_train: Training data
            
        Returns:
            Dictionary with interpretability results
        """
        logger.info("Step 4: Model Interpretability")
        
        try:
            # Create interpreter
            interpreter = ModelInterpreter(best_model, X_train)
            
            # Calculate SHAP values
            interpreter.calculate_shap_values()
            
            # Create interpretability directory
            interp_dir = os.path.join(self.output_dir, 'interpretability')
            os.makedirs(interp_dir, exist_ok=True)
            
            # Create various plots
            interpreter.plot_feature_importance(
                plot_type='bar',
                save_path=os.path.join(interp_dir, 'feature_importance_bar.png')
            )
            
            interpreter.plot_feature_importance(
                plot_type='beeswarm',
                save_path=os.path.join(interp_dir, 'feature_importance_beeswarm.png')
            )
            
            # Create instance explanations
            interpreter.plot_waterfall(
                instance_idx=0,
                save_path=os.path.join(interp_dir, 'waterfall_instance_0.png')
            )
            
            interpreter.plot_force_plot(
                instance_idx=0,
                save_path=os.path.join(interp_dir, 'force_plot_instance_0.png')
            )
            
            # Create explanation summary
            summary = interpreter.create_explanation_summary(
                instance_idx=0,
                save_dir=interp_dir
            )
            
            # Save interpretability results
            interpreter.save_interpretability_results(interp_dir)
            
            interpretability_results = {
                'summary': summary,
                'feature_importance_calculated': True,
                'instance_explanations_created': True
            }
            
            self.results['interpretability'] = interpretability_results
            
            logger.info("Model interpretability analysis completed")
            return interpretability_results
            
        except Exception as e:
            logger.error(f"Error in model interpretability: {e}")
            return {}
    
    def create_final_report(self) -> dict:
        """
        Create comprehensive final report
        
        Returns:
            Dictionary with final report
        """
        logger.info("Step 5: Creating Final Report")
        
        try:
            # Compile all results
            final_report = {
                'execution_timestamp': datetime.now().isoformat(),
                'sprint_phase': 'Week 1-2 Model Development',
                'results': self.results,
                'summary': {
                    'total_models_compared': len(self.results.get('model_comparison', {}).get('results', {})),
                    'best_model': self.results.get('model_comparison', {}).get('best_model'),
                    'best_r2_score': self.results.get('model_comparison', {}).get('best_r2_score'),
                    'optimization_completed': 'hyperparameter_optimization' in self.results,
                    'interpretability_completed': 'interpretability' in self.results
                }
            }
            
            # Save final report
            report_path = os.path.join(self.output_dir, 'final_report.json')
            with open(report_path, 'w') as f:
                json.dump(final_report, f, indent=2, default=str)
            
            # Create summary text report
            self._create_text_report(final_report)
            
            logger.info("Final report created successfully")
            return final_report
            
        except Exception as e:
            logger.error(f"Error creating final report: {e}")
            return {}
    
    def _create_text_report(self, final_report: dict):
        """Create a human-readable text report"""
        try:
            report_lines = [
                "=" * 80,
                "WEEK 1-2 MODEL DEVELOPMENT SPRINT - FINAL REPORT",
                "=" * 80,
                f"Execution Date: {final_report['execution_timestamp']}",
                f"Sprint Phase: {final_report['sprint_phase']}",
                "",
                "EXECUTIVE SUMMARY:",
                "-" * 40,
                f"• Total Models Compared: {final_report['summary']['total_models_compared']}",
                f"• Best Model: {final_report['summary']['best_model']}",
                f"• Best R² Score: {final_report['summary']['best_r2_score']:.4f}",
                f"• Hyperparameter Optimization: {'Completed' if final_report['summary']['optimization_completed'] else 'Failed'}",
                f"• Model Interpretability: {'Completed' if final_report['summary']['interpretability_completed'] else 'Failed'}",
                "",
                "DETAILED RESULTS:",
                "-" * 40,
            ]
            
            # Add model comparison details
            if 'model_comparison' in final_report['results']:
                mc_results = final_report['results']['model_comparison']
                report_lines.extend([
                    "MODEL COMPARISON:",
                    f"• Successful Models: {mc_results['successful_models']}",
                    f"• Total Models: {mc_results['total_models']}",
                    f"• Best Model: {mc_results['best_model']}",
                    f"• Best R² Score: {mc_results['best_r2_score']:.4f}",
                    ""
                ])
            
            # Add optimization details
            if 'hyperparameter_optimization' in final_report['results']:
                opt_results = final_report['results']['hyperparameter_optimization']
                report_lines.extend([
                    "HYPERPARAMETER OPTIMIZATION:",
                    f"• Models Optimized: {opt_results['models_optimized']}",
                    f"• Best Optimized Model: {opt_results['best_model']}",
                    f"• Best Optimized Score: {opt_results['best_score']:.4f}",
                    f"• Total Optimization Time: {opt_results['total_optimization_time']:.2f}s",
                    ""
                ])
            
            # Add interpretability details
            if 'interpretability' in final_report['results']:
                interp_results = final_report['results']['interpretability']
                report_lines.extend([
                    "MODEL INTERPRETABILITY:",
                    f"• SHAP Analysis: {'Completed' if interp_results.get('feature_importance_calculated') else 'Failed'}",
                    f"• Instance Explanations: {'Completed' if interp_results.get('instance_explanations_created') else 'Failed'}",
                    ""
                ])
            
            # Add next steps
            report_lines.extend([
                "NEXT STEPS:",
                "-" * 40,
                "1. Review the detailed results in the output directory",
                "2. Examine the best model's performance metrics",
                "3. Review SHAP analysis for model insights",
                "4. Proceed to Week 3-4: Production Deployment",
                "",
                "OUTPUT FILES:",
                "-" * 40,
                "• model_comparison/ - Model comparison results and plots",
                "• hyperparameter_optimization/ - Optimization results",
                "• interpretability/ - SHAP analysis and explanations",
                "• final_report.json - Complete results summary",
                "• week1_2_execution.log - Execution log",
                "",
                "=" * 80,
                "SPRINT COMPLETED SUCCESSFULLY!",
                "=" * 80
            ])
            
            # Save text report
            text_report_path = os.path.join(self.output_dir, 'sprint_summary.txt')
            with open(text_report_path, 'w') as f:
                f.write('\n'.join(report_lines))
            
            logger.info(f"Text report saved to {text_report_path}")
            
        except Exception as e:
            logger.error(f"Error creating text report: {e}")
    
    def run_complete_sprint(self) -> dict:
        """
        Execute the complete Week 1-2 sprint
        
        Returns:
            Dictionary with complete sprint results
        """
        logger.info("Starting Week 1-2 Model Development Sprint")
        
        start_time = time.time()
        
        try:
            # Step 1: Data validation
            self.run_data_validation()
            
            # Step 2: Model comparison
            comparison_results = self.run_model_comparison()
            
            if not comparison_results:
                logger.error("Model comparison failed. Stopping sprint.")
                return {}
            
            # Step 3: Hyperparameter optimization
            # Load training data for optimization
            train_df, val_df, test_df = load_phase2_data(self.data_path)
            selected_features = load_production_features(self.model_path)
            X_train, y_train, _, _, _, _ = prepare_model_data(train_df, val_df, test_df, selected_features)
            
            optimization_results = self.run_hyperparameter_optimization(X_train, y_train)
            
            # Step 4: Model interpretability
            # Load the best model for interpretability
            best_model_path = os.path.join(self.output_dir, 'model_comparison', 'best_models', 
                                           f"{comparison_results['best_model']}_best_model.joblib")
            
            if os.path.exists(best_model_path):
                import joblib
                best_model = joblib.load(best_model_path)
                X_train_df = pd.DataFrame(X_train, columns=selected_features)
                
                interpretability_results = self.run_model_interpretability(best_model, X_train_df)
            
            # Step 5: Create final report
            final_report = self.create_final_report()
            
            total_time = time.time() - start_time
            
            logger.info(f"Week 1-2 Sprint completed successfully in {total_time:.2f}s!")
            logger.info(f"Best model: {final_report['summary']['best_model']}")
            logger.info(f"Best R² score: {final_report['summary']['best_r2_score']:.4f}")
            logger.info(f"Results saved to: {self.output_dir}")
            
            return final_report
            
        except Exception as e:
            logger.error(f"Error in complete sprint execution: {e}")
            return {}


def main():
    """Main execution function"""
    print("Starting Week 1-2 Model Development Sprint")
    print("=" * 60)
    
    # Initialize and run sprint
    sprint = Week1_2Sprint()
    results = sprint.run_complete_sprint()
    
    if results:
        print("\nSPRINT COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print(f"Best Model: {results['summary']['best_model']}")
        print(f"Best R² Score: {results['summary']['best_r2_score']:.4f}")
        print(f"Results Directory: {sprint.output_dir}")
        print("\nCheck the sprint_summary.txt file for detailed results!")
    else:
        print("Sprint failed. Check the logs for details.")


if __name__ == "__main__":
    main()
