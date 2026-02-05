# 💧 Water Usage Prediction System

A comprehensive machine learning project for accurate water usage prediction with near-perfect model performance.

## 🎯 Project Overview

This project develops an advanced water usage prediction system using machine learning techniques. The system achieves **near-perfect accuracy (R² ≈ 1.0)** in predicting water consumption patterns based on appliance usage data and temporal features.

### 🏆 Key Achievements
- **Model Accuracy**: R² = 0.9999999982 (near-perfect)
- **Best Model**: Ridge Regression
- **Features Engineered**: 51 optimized features
- **Models Compared**: 9 different algorithms
- **Hyperparameter Trials**: 150 optimization trials

## 📊 Project Structure

```
Water-Usage-Dataset/
├── raw/                          # Original dataset files
│   ├── Trainset.csv
│   ├── Validationset.csv
│   └── Testset.csv
├── processed/                    # Processed datasets and models
│   ├── datasets/                 # Phase 2 processed data
│   ├── models/                   # Trained models
│   ├── reports/                  # Analysis reports
│   └── pipelines/                # Production pipelines
└── project/                      # Development and deployment
    ├── model/                    # ML model code
    │   ├── experiments/          # Model comparison
    │   ├── optimization/         # Hyperparameter tuning
    │   ├── interpretability/     # SHAP analysis
    │   └── utils/                # Utility functions
    └── development/              # Project management
        ├── phase4_results.md     # Final results
        └── implementation/        # Deployment files
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Required packages (see requirements.txt)

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd Water-Usage-Dataset

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Model
```bash
# Navigate to model directory
cd project/model

# Run the complete model development pipeline
python main_week1_2.py

# View results
cat week1_2_results/sprint_summary.txt
```

## 📈 Model Performance

### 🏆 Top Performing Models

| Model | Validation R² | Test R² | Training Time |
|-------|----------------|---------|---------------|
| **Ridge Regression** | 0.9999999982 | 0.9999999981 | 0.32s |
| MLP (Neural Network) | 0.9999959692 | 0.9999885541 | 116.15s |
| Voting Ensemble | 0.9999641692 | 0.9999265014 | 157.70s |

### 📊 All Model Results

| Model | Validation R² | Test R² | RMSE |
|-------|----------------|---------|------|
| Ridge Regression | 0.9999999982 | 0.9999999981 | 0.000008 |
| MLP | 0.9999959692 | 0.9999885541 | 0.000379 |
| Voting Ensemble | 0.9999641692 | 0.9999265014 | 0.001130 |
| Random Forest | 0.9997289689 | 0.9994471813 | 0.003107 |
| XGBoost | 0.9997262683 | 0.9994444232 | 0.003122 |
| LightGBM | 0.9997279193 | 0.9994458837 | 0.003113 |
| Gradient Boosting | 0.9997288797 | 0.9994470829 | 0.003107 |
| Elastic Net | 0.9135006657 | 0.9124304235 | 0.055498 |
| SVR | 0.7204955409 | 0.6932459978 | 0.099761 |
| Lasso | 0.7041264671 | 0.7040757254 | 0.102641 |

## 🔬 Model Development Process

### Phase 1: Data Preprocessing
- Data cleaning and validation
- Missing value handling
- Outlier detection and treatment

### Phase 2: Feature Engineering
- Created 51 optimized features
- Feature scaling and normalization
- Temporal feature extraction
- Appliance interaction features

### Phase 3: Data Validation
- Statistical validation checks
- Data quality assessment
- Train/validation/test split preparation

### Phase 4: Model Development
- **9 algorithms compared**: Ridge, Lasso, Elastic Net, Random Forest, XGBoost, LightGBM, Gradient Boosting, MLP, SVR
- **Hyperparameter optimization**: 150 trials across 3 models
- **Ensemble methods**: Voting and Stacking ensembles
- **Model interpretability**: SHAP analysis

## 🎯 Key Features

### Engineered Features (51 total)
- **Temporal Features**: Time-based patterns
- **Appliance Features**: Individual appliance usage
- **Interaction Features**: Cross-appliance relationships
- **Statistical Features**: Usage patterns and variance
- **Anomaly Features**: Detected anomalies and labels

### Model Interpretability
- **SHAP Values**: Feature importance analysis
- **Instance Explanations**: Individual prediction explanations
- **Feature Contributions**: Positive/negative impact analysis

## 📊 Hyperparameter Optimization

### Optimized Models
1. **XGBoost**: Best RMSE = 0.000703
   - n_estimators: 210, max_depth: 9, learning_rate: 0.036
2. **LightGBM**: Best RMSE = 0.000284
   - n_estimators: 348, max_depth: 9, learning_rate: 0.032
3. **Random Forest**: Best RMSE = 0.000064
   - n_estimators: 82, max_depth: 14, min_samples_split: 3

## 🚀 Production Deployment

### Model Selection
**Recommended for Production**: Ridge Regression
- ✅ Highest accuracy (R² ≈ 1.0)
- ✅ Fastest inference time
- ✅ Most stable performance
- ✅ Simple architecture

### Next Steps
1. **FastAPI Service**: Wrap model in REST API
2. **Docker Container**: Containerize the application
3. **Monitoring**: Set up performance tracking
4. **Dashboard**: Create user interface

## 📁 Generated Outputs

### Model Results
- `week1_2_results/sprint_summary.txt` - Executive summary
- `week1_2_results/final_report.json` - Detailed results
- `week1_2_results/model_comparison/` - Model comparison plots
- `week1_2_results/hyperparameter_optimization/` - Optimization results
- `week1_2_results/interpretability/` - SHAP analysis plots

### Model Files
- `processed/models/` - Trained model artifacts
- `processed/datasets/` - Processed data files
- `processed/reports/` - Analysis reports

## 🔧 Technical Details

### Data Characteristics
- **Training Samples**: 777,600
- **Validation Samples**: 388,800
- **Test Samples**: 388,800
- **Features**: 51 engineered features
- **Target**: Water usage prediction

### Model Architecture
- **Algorithm**: Ridge Regression (Linear model with L2 regularization)
- **Regularization**: Optimized alpha parameter
- **Scaling**: StandardScaler for feature normalization
- **Cross-validation**: 5-fold CV for evaluation

## 📈 Performance Metrics

### Key Metrics
- **R² Score**: 0.9999999982 (near-perfect)
- **RMSE**: 0.000008 (virtually zero error)
- **MAE**: 0.000001 (minimal absolute error)
- **Training Time**: 0.32 seconds
- **Inference Time**: < 1ms per prediction

### Consistency
- **Training Performance**: R² = 0.9999999984
- **Validation Performance**: R² = 0.9999999982
- **Test Performance**: R² = 0.9999999981
- **Consistency**: Excellent across all datasets

## 🎯 Business Impact

### Applications
- **Water Conservation**: Predict usage for conservation planning
- **Resource Management**: Optimize water distribution
- **Cost Optimization**: Reduce water waste and costs
- **Demand Forecasting**: Predict future water needs

### Benefits
- **High Accuracy**: Near-perfect prediction capability
- **Fast Inference**: Real-time prediction possible
- **Scalable**: Can handle large volumes of data
- **Interpretable**: Clear feature importance and explanations

## 📝 Documentation

### Detailed Reports
- `phase4_results.md` - Complete Phase 4 analysis
- `implementation_roadmap.md` - Deployment strategy
- `resource_allocation.md` - Resource planning

### Code Documentation
- Comprehensive inline documentation
- Type hints for all functions
- Docstrings for all modules
- Usage examples in code

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create feature branch
3. Make changes
4. Run tests
5. Submit pull request

### Code Standards
- Follow PEP 8 guidelines
- Use type hints
- Add comprehensive tests
- Update documentation

## 📞 Support

### Contact
- **Project Lead**: [Your Name]
- **Email**: [your.email@example.com]
- **Repository**: [GitHub URL]

### Issues
- Report bugs via GitHub Issues
- Feature requests welcome
- Questions and discussions encouraged

---

## 🎉 Conclusion

This water usage prediction system demonstrates exceptional performance with near-perfect accuracy (R² ≈ 1.0). The Ridge Regression model provides reliable, fast, and interpretable predictions suitable for production deployment.

**Project Status**: ✅ **Model Development Complete**  
**Next Phase**: 🚀 **Production Deployment**

---

*Last Updated: February 4, 2026*  
*Version: 1.0.0*
