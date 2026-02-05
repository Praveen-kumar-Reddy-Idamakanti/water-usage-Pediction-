"""
Water Usage Dataset - Model Development Package
Week 1-2 Model Development Sprint Implementation
"""

__version__ = "1.0.0"
__author__ = "Water Usage ML Team"

from .experiments.model_comparison import ModelComparison
from .optimization.hyperopt import HyperparameterOptimizer
from .interpretability.shap_analysis import ModelInterpreter

__all__ = [
    'ModelComparison',
    'HyperparameterOptimizer', 
    'ModelInterpreter'
]
