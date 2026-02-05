# Water Usage Dataset Preprocessing Plan

## Overview

This document outlines a comprehensive preprocessing strategy for the Water Usage Dataset to prepare it for machine learning applications. The plan addresses data quality issues, feature engineering, and optimization for model performance.

## 1. Data Quality Assessment

### 1.1 Initial Validation
- **Verify Data Integrity**: Check for corrupted records, inconsistent formatting
- **Validate Ranges**: Ensure water usage values fall within expected physical limits
- **Cross-Dataset Consistency**: Verify train/test/validation splits have similar distributions

### 1.2 Missing Value Handling
- **Current Status**: No missing values detected
- **Preventive Measures**: Implement robust missing value detection for future data
- **Imputation Strategy**: If missing values appear, use appliance-specific median values

## 2. Data Cleaning

### 2.1 Outlier Detection and Treatment
```python
# Statistical approach for outlier detection
def detect_outliers(df, column, method='iqr'):
    if method == 'iqr':
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        return df[(df[column] < lower_bound) | (df[column] > upper_bound)]
```

#### Outlier Treatment Strategies:
- **Conservative Approach**: Cap extreme values at 99th percentile
- **Domain Knowledge**: Validate outliers against realistic water usage patterns
- **Flagging System**: Create binary flags for outlier records

### 2.2 Data Consistency Checks
- **Physical Constraints**: Ensure TOTAL ≥ sum of individual appliances
- **Negative Values**: Check for and remove any negative water usage
- **Precision Issues**: Standardize float precision across all features

## 3. Feature Engineering

### 3.1 Temporal Features (Future Enhancement)
- **Time-based Features**: Hour of day, day of week, month (if timestamps added)
- **Seasonal Features**: Season indicators, holiday flags
- **Lag Features**: Previous time-step usage values

### 3.2 Derived Features
```python
# Ratio-based features
df['toilet_ratio'] = df['Class_StToilet'] / (df['TOTAL'] + 1e-6)
df['shower_ratio'] = df['Class_StShower'] / (df['TOTAL'] + 1e-6)
df['faucet_ratio'] = df['Class_StFaucet'] / (df['TOTAL'] + 1e-6)

# Usage pattern features
df['active_appliances'] = (df.iloc[:,1:] > 0).sum(axis=1)
df['dominant_appliance'] = df.iloc[:,1:].idxmax(axis=1)
df['usage_intensity'] = df['TOTAL'] / (df['active_appliances'] + 1e-6)
```

### 3.3 Interaction Features
- **Toilet-Shower Interaction**: Combined bathroom usage indicator
- **Kitchen Usage Index**: Combined faucet and dishwasher usage
- **Laundry Day Indicator**: High clothes washer usage patterns

### 3.4 Statistical Features
- **Moving Averages**: Short-term usage trends
- **Usage Variance**: Volatility in consumption patterns
- **Peak Usage Indicators**: Binary flags for high consumption events

## 4. Data Transformation

### 4.1 Scaling and Normalization
```python
# Standardization for normally distributed features
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
df_scaled = scaler.fit_transform(df[numeric_columns])

# Log transformation for skewed distributions
df['TOTAL_log'] = np.log1p(df['TOTAL'])
df['Class_StToilet_log'] = np.log1p(df['Class_StToilet'])
```

#### Scaling Strategy:
- **StandardScaler**: For features with approximately normal distribution
- **RobustScaler**: For features with outliers
- **MinMaxScaler**: For neural network applications
- **Log Transform**: For highly skewed features

### 4.2 Sparsity Handling
```python
# Binary indicators for usage events
for col in appliance_columns:
    df[f'{col}_active'] = (df[col] > 0).astype(int)

# Zero-inflated modeling approach
from statsmodels.discrete.count_model import ZeroInflatedPoisson
```

## 5. Dimensionality Reduction

### 5.1 Feature Selection
```python
# Correlation-based feature selection
correlation_matrix = df.corr()
high_corr_features = correlation_matrix[abs(correlation_matrix['TOTAL']) > 0.1].index

# Mutual information for non-linear relationships
from sklearn.feature_selection import mutual_info_regression
mi_scores = mutual_info_regression(X, y)
```

### 5.2 Principal Component Analysis
- **PCA Application**: Reduce multicollinearity among appliance features
- **Variance Retention**: Preserve 95% of variance
- **Interpretability**: Maintain ability to map back to original features

## 6. Data Splitting and Sampling

### 6.1 Imbalanced Data Handling
```python
# Oversampling minority class (non-zero usage)
from imblearn.over_sampling import SMOTE
smote = SMOTE(sampling_strategy='auto', random_state=42)
X_resampled, y_resampled = smote.fit_resample(X, y)

# Undersampling majority class (zero usage)
from imblearn.under_sampling import RandomUnderSampler
rus = RandomUnderSampler(sampling_strategy='auto', random_state=42)
```

### 6.2 Stratified Sampling
- **Usage-based Stratification**: Ensure proportional representation of usage events
- **Temporal Stratification**: If time data available, maintain temporal distribution
- **Cross-Validation**: Use stratified k-fold for robust evaluation

## 7. Advanced Preprocessing Techniques

### 7.1 Anomaly Detection Integration
```python
# Isolation Forest for anomaly detection
from sklearn.ensemble import IsolationForest
iso_forest = IsolationForest(contamination=0.1, random_state=42)
anomalies = iso_forest.fit_predict(df[numeric_columns])
```

### 7.2 Clustering for Pattern Discovery
```python
# K-means clustering for usage pattern identification
from sklearn.cluster import KMeans
kmeans = KMeans(n_clusters=5, random_state=42)
usage_patterns = kmeans.fit_predict(df[appliance_columns])
```

## 8. Pipeline Implementation

### 8.1 Scikit-learn Pipeline
```python
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

preprocessor = ColumnTransformer(
    transformers=[
        ('num', StandardScaler(), numeric_features),
        ('cat', OneHotEncoder(), categorical_features)
    ])

pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('feature_selection', SelectKBest(f_regression, k=10)),
    ('model', RandomForestRegressor())
])
```

### 8.2 Custom Transformers
```python
from sklearn.base import BaseEstimator, TransformerMixin

class WaterUsageFeatures(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self
    
    def transform(self, X):
        X = X.copy()
        # Add custom feature engineering
        X['usage_intensity'] = X['TOTAL'] / (X.iloc[:,1:] > 0).sum(axis=1)
        return X
```

## 9. Validation and Quality Assurance

### 9.1 Data Distribution Checks
- **Kolmogorov-Smirnov Test**: Compare train/test distributions
- **Chi-square Test**: For categorical feature distributions
- **Visual Validation**: Distribution plots before/after preprocessing

### 9.2 Performance Metrics
- **Data Quality Score**: Composite metric for preprocessing effectiveness
- **Model Performance Comparison**: Before/after preprocessing
- **Processing Time**: Efficiency metrics for large datasets

## 10. Implementation Timeline

### Phase 1: Basic Cleaning (Week 1)
- Data validation and outlier detection
- Missing value handling implementation
- Basic feature engineering

### Phase 2: Advanced Features (Week 2)
- Derived features creation
- Scaling and normalization
- Sparsity handling techniques

### Phase 3: Pipeline Development (Week 3)
- Scikit-learn pipeline implementation
- Custom transformers development
- Cross-validation framework

### Phase 4: Optimization (Week 4)
- Hyperparameter tuning for preprocessing
- Performance optimization
- Documentation and testing

## 11. Monitoring and Maintenance

### 11.1 Data Drift Detection
```python
# Population Stability Index (PSI)
def calculate_psi(expected, actual, bucket_type='quantiles'):
    # Implementation for monitoring data drift
    pass
```

### 11.2 Automated Quality Checks
- **Daily Data Validation**: Automated scripts for new data
- **Performance Monitoring**: Track preprocessing impact on model performance
- **Alert System**: Notifications for data quality issues

## 12. Success Metrics

### 12.1 Quantitative Metrics
- **Model Performance Improvement**: R², MAE, RMSE improvements
- **Processing Efficiency**: Time and memory usage optimization
- **Data Quality Score**: Composite quality indicator

### 12.2 Qualitative Metrics
- **Feature Interpretability**: Business understanding of engineered features
- **Reproducibility**: Consistent preprocessing across runs
- **Maintainability**: Code documentation and modularity

## Conclusion

This preprocessing plan provides a comprehensive framework for transforming the raw water usage dataset into a high-quality, model-ready format. The approach balances statistical rigor with practical considerations for real-world deployment. Implementation should be iterative, with continuous monitoring and optimization based on model performance and business requirements.

The plan addresses the unique challenges of the dataset, including high sparsity and the need for specialized techniques to handle imbalanced distributions. By following this structured approach, we can maximize the predictive potential of the water usage data while ensuring robustness and scalability.
