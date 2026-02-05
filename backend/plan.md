# 🚀 Backend Architecture Plan

*Water Usage Prediction System - FastAPI Backend*

---

## 📋 **Project Overview**

This backend plan coordinates with the **AI folder** to provide a comprehensive REST API for water usage prediction. The AI folder contains the complete ML pipeline with trained models, data processing utilities, and interpretability tools.

### **🏗️ Architecture Overview**
```
Frontend → Backend API → AI/Model Services → Database/Storage
    ↓           ↓              ↓                ↓
  React      FastAPI      ML Models        PostgreSQL
  App        Routes        Predictions      + Redis
```

---

## 🎯 **Core Objectives**

### **Primary Goals:**
1. **Serve ML Predictions** - Expose AI models via REST API
2. **Data Management** - Handle input/output data efficiently
3. **Model Coordination** - Integrate with AI folder components
4. **Real-time Processing** - Fast prediction responses
5. **Monitoring & Logging** - Track performance and usage

### **Key Features:**
- **Real-time water usage prediction**
- **Batch prediction capabilities**
- **Model performance monitoring**
- **Data validation and preprocessing**
- **Interpretability insights**
- **User management and authentication**

---

## 📁 **Backend Directory Structure**

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database connection and models
│   ├── dependencies.py        # FastAPI dependencies
│   └── middleware.py          # Custom middleware
├── api/
│   ├── __init__.py
│   ├── v1/
│   │   ├── __init__.py
│   │   ├── endpoints/
│   │   │   ├── __init__.py
│   │   │   ├── predictions.py    # Prediction endpoints
│   │   │   ├── models.py         # Model management
│   │   │   ├── data.py           # Data operations
│   │   │   ├── analytics.py      # Analytics and insights
│   │   │   ├── health.py         # Health check
│   │   │   └── interpretability.py # SHAP analysis
│   │   └── api.py               # API router aggregation
│   └── deps.py                  # API dependencies
├── core/
│   ├── __init__.py
│   ├── security.py             # Authentication & authorization
│   ├── config.py              # Core configuration
│   └── logging.py             # Logging setup
├── services/
│   ├── __init__.py
│   ├── prediction_service.py   # Main prediction logic
│   ├── model_service.py       # Model management
│   ├── data_service.py        # Data processing
│   ├── interpretability_service.py # SHAP analysis
│   └── monitoring_service.py  # Performance monitoring
├── models/
│   ├── __init__.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── user.py            # User model
│   │   ├── prediction.py      # Prediction record
│   │   └── model_metrics.py   # Model performance
│   └── schemas/
│       ├── __init__.py
│       ├── prediction.py      # Prediction schemas
│       ├── user.py            # User schemas
│       └── response.py        # Response schemas
├── utils/
│   ├── __init__.py
│   ├── ai_integration.py      # AI folder integration
│   ├── data_validator.py      # Input validation
│   ├── preprocessing.py       # Data preprocessing
│   └── helpers.py             # Utility functions
├── tests/
│   ├── __init__.py
│   ├── test_api/
│   ├── test_services/
│   └── test_utils/
├── scripts/
│   ├── init_db.py             # Database initialization
│   ├── load_models.py         # Load AI models
│   └── migrate.py             # Database migrations
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Docker configuration
├── docker-compose.yml         # Docker compose setup
└── .env.example              # Environment variables template
```

---

## 🛣️ **API Routes & Controllers**

### **🎯 Prediction Routes (`/api/v1/predictions`)**

#### **POST /api/v1/predictions/single**
**Purpose**: Single water usage prediction
**Controller**: `PredictionController`
**Service**: `PredictionService`

```python
# Request Body
{
    "features": {
        "TOTAL_scaled": 0.75,
        "anomaly_label": 0,
        "usage_std_scaled": 0.45,
        "max_appliance_usage_scaled": 0.82,
        "Class_StFaucet_scaled": 0.33,
        # ... 46 more features
    },
    "model_type": "ridge"  # optional, defaults to best model
}

# Response
{
    "prediction_id": "uuid-string",
    "prediction": 123.45,
    "confidence": 0.9999999982,
    "model_used": "ridge",
    "processing_time_ms": 15,
    "timestamp": "2026-02-04T18:49:29Z",
    "features_processed": 51
}
```

#### **POST /api/v1/predictions/batch**
**Purpose**: Batch predictions for multiple records
**Controller**: `PredictionController`
**Service**: `PredictionService`

```python
# Request Body
{
    "records": [
        {"features": {...}, "record_id": "1"},
        {"features": {...}, "record_id": "2"},
        # ... up to 1000 records
    ],
    "model_type": "ridge"
}

# Response
{
    "batch_id": "uuid-string",
    "predictions": [
        {"record_id": "1", "prediction": 123.45, "confidence": 0.999},
        {"record_id": "2", "prediction": 156.78, "confidence": 0.998}
    ],
    "total_processed": 2,
    "processing_time_ms": 45,
    "model_used": "ridge"
}
```

#### **GET /api/v1/predictions/{prediction_id}**
**Purpose**: Retrieve prediction details
**Controller**: `PredictionController`
**Service**: `PredictionService`

```python
# Response
{
    "prediction_id": "uuid-string",
    "prediction": 123.45,
    "confidence": 0.9999999982,
    "model_used": "ridge",
    "features": {...},
    "interpretability": {
        "feature_importance": {...},
        "shap_values": [...]
    },
    "created_at": "2026-02-04T18:49:29Z"
}
```

---

### **🤖 Model Management Routes (`/api/v1/models`)**

#### **GET /api/v1/models**
**Purpose**: List available models
**Controller**: `ModelController`
**Service**: `ModelService`

```python
# Response
{
    "models": [
        {
            "name": "ridge",
            "type": "regression",
            "accuracy": 0.9999999982,
            "status": "active",
            "training_date": "2026-02-04",
            "features_count": 51,
            "size_mb": 0.8
        },
        {
            "name": "mlp",
            "type": "neural_network",
            "accuracy": 0.9999885541,
            "status": "active",
            "training_date": "2026-02-04",
            "features_count": 51,
            "size_mb": 2.1
        }
    ],
    "total_models": 10
}
```

#### **GET /api/v1/models/{model_name}**
**Purpose**: Get detailed model information
**Controller**: `ModelController`
**Service**: `ModelService`

```python
# Response
{
    "name": "ridge",
    "type": "regression",
    "accuracy": 0.9999999982,
    "validation_metrics": {
        "r2": 0.9999999982,
        "rmse": 0.000008,
        "mae": 0.000001
    },
    "test_metrics": {
        "r2": 0.9999999981,
        "rmse": 0.000008,
        "mae": 0.000001
    },
    "hyperparameters": {...},
    "feature_importance": {...},
    "training_time_seconds": 0.32,
    "status": "active"
}
```

#### **POST /api/v1/models/{model_name}/reload**
**Purpose**: Reload model from AI folder
**Controller**: `ModelController`
**Service**: `ModelService`

```python
# Response
{
    "message": "Model reloaded successfully",
    "model_name": "ridge",
    "reload_time_ms": 150,
    "new_accuracy": 0.9999999982
}
```

---

### **📊 Analytics Routes (`/api/v1/analytics`)**

#### **GET /api/v1/analytics/performance**
**Purpose**: Get model performance analytics
**Controller**: `AnalyticsController`
**Service**: `MonitoringService`

```python
# Query Parameters
# ?start_date=2026-02-01&end_date=2026-02-04&model=ridge

# Response
{
    "period": {
        "start_date": "2026-02-01",
        "end_date": "2026-02-04"
    },
    "model_performance": {
        "total_predictions": 15420,
        "average_confidence": 0.9999999975,
        "processing_time_avg_ms": 12,
        "error_rate": 0.0001
    },
    "usage_patterns": {
        "peak_hours": [8, 18, 20],
        "daily_predictions": [5120, 4890, 5410],
        "feature_correlations": {...}
    }
}
```

#### **GET /api/v1/analytics/usage**
**Purpose**: Get API usage statistics
**Controller**: `AnalyticsController`
**Service**: `MonitoringService`

```python
# Response
{
    "total_requests": 50000,
    "successful_requests": 49995,
    "failed_requests": 5,
    "average_response_time_ms": 15,
    "endpoints_usage": {
        "/predictions/single": 35000,
        "/predictions/batch": 12000,
        "/models": 2000,
        "/analytics/performance": 1000
    },
    "daily_breakdown": {
        "2026-02-01": 15000,
        "2026-02-02": 18000,
        "2026-02-03": 17000
    }
}
```

---

### **🔍 Interpretability Routes (`/api/v1/interpretability`)**

#### **POST /api/v1/interpretability/explain**
**Purpose**: Get SHAP explanations for predictions
**Controller**: `InterpretabilityController`
**Service**: `InterpretabilityService`

```python
# Request Body
{
    "features": {...},
    "model_type": "ridge",
    "explanation_type": "feature_importance"  # or "waterfall", "force"
}

# Response
{
    "explanation_id": "uuid-string",
    "feature_importance": {
        "TOTAL_scaled": -0.024014899640468067,
        "anomaly_label": 0.000004628992153913075,
        "is_anomaly": 0.0000011572480522028025,
        "usage_std_scaled": 0.000001123216320811431,
        # ... all 51 features
    },
    "base_value": 0.024044116587500844,
    "prediction": 123.45,
    "top_positive_contributors": [
        {"feature": "anomaly_label", "contribution": 0.000005},
        {"feature": "is_anomaly", "contribution": 0.000001}
    ],
    "top_negative_contributors": [
        {"feature": "TOTAL_scaled", "contribution": -0.024},
        {"feature": "TOTAL_log_scaled", "contribution": -0.000034}
    ]
}
```

#### **GET /api/v1/interpretability/summary/{model_name}**
**Purpose**: Get model-wide interpretability summary
**Controller**: `InterpretabilityController`
**Service**: `InterpretabilityService`

```python
# Response
{
    "model_name": "ridge",
    "global_feature_importance": {
        "TOTAL_scaled": 0.85,
        "anomaly_label": 0.08,
        "usage_std_scaled": 0.03,
        # ... top 10 features
    },
    "summary_statistics": {
        "total_explanations_generated": 1000,
        "average_feature_count": 51,
        "most_influential_feature": "TOTAL_scaled",
        "least_influential_features": [...]
    }
}
```

---

### **📋 Data Management Routes (`/api/v1/data`)**

#### **POST /api/v1/data/validate**
**Purpose**: Validate input data format
**Controller**: `DataController`
**Service**: `DataService`

```python
# Request Body
{
    "features": {...},
    "validation_level": "strict"  # or "basic"
}

# Response
{
    "is_valid": true,
    "validation_errors": [],
    "warnings": [
        "Some features are near their maximum values"
    ],
    "feature_statistics": {
        "total_features": 51,
        "missing_values": 0,
        "outliers_detected": 2,
        "data_quality_score": 0.98
    }
}
```

#### **POST /api/v1/data/preprocess**
**Purpose**: Preprocess raw data
**Controller**: `DataController`
**Service**: `DataService`

```python
# Request Body
{
    "raw_data": {
        "TOTAL": 123.45,
        "Class_StFaucet": 45.67,
        # ... raw features
    },
    "target_features": 51
}

# Response
{
    "processed_features": {
        "TOTAL_scaled": 0.75,
        "anomaly_label": 0,
        "usage_std_scaled": 0.45,
        # ... all 51 processed features
    },
    "preprocessing_steps": [
        "feature_scaling",
        "anomaly_detection",
        "feature_engineering"
    ],
    "processing_time_ms": 25
}
```

---

### **🏥 Health & Monitoring Routes (`/api/v1/health`)**

#### **GET /api/v1/health**
**Purpose**: Basic health check
**Controller**: `HealthController`
**Service**: `MonitoringService`

```python
# Response
{
    "status": "healthy",
    "timestamp": "2026-02-04T18:49:29Z",
    "version": "1.0.0",
    "uptime_seconds": 86400,
    "memory_usage_mb": 256,
    "cpu_usage_percent": 15.5
}
```

#### **GET /api/v1/health/detailed**
**Purpose**: Detailed system health
**Controller**: `HealthController`
**Service**: `MonitoringService`

```python
# Response
{
    "status": "healthy",
    "timestamp": "2026-02-04T18:49:29Z",
    "services": {
        "database": {
            "status": "healthy",
            "connection_time_ms": 5,
            "active_connections": 12
        },
        "redis": {
            "status": "healthy",
            "connection_time_ms": 2,
            "memory_usage_mb": 128
        },
        "ai_models": {
            "status": "healthy",
            "loaded_models": 10,
            "prediction_cache_hit_rate": 0.85
        }
    },
    "performance": {
        "avg_response_time_ms": 12,
        "requests_per_second": 150,
        "error_rate": 0.0001
    }
}
```

---

## 🔧 **Service Layer Architecture**

### **🎯 PredictionService**
**Location**: `backend/services/prediction_service.py`
**Purpose**: Core prediction logic coordinating with AI folder

```python
class PredictionService:
    def __init__(self):
        self.ai_integration = AIIntegration()
        self.model_service = ModelService()
        self.interpretability_service = InterpretabilityService()
    
    async def predict_single(self, features: dict, model_type: str = "ridge"):
        """Single prediction using AI models"""
        # Load model from AI folder
        model = await self.model_service.get_model(model_type)
        
        # Preprocess features
        processed_features = await self.ai_integration.preprocess_features(features)
        
        # Make prediction
        prediction = await self.ai_integration.predict(model, processed_features)
        
        # Generate interpretability
        interpretability = await self.interpretability_service.explain(
            model, processed_features, prediction
        )
        
        return {
            "prediction": prediction,
            "confidence": model.get_accuracy(),
            "interpretability": interpretability,
            "model_used": model_type
        }
    
    async def predict_batch(self, records: list, model_type: str = "ridge"):
        """Batch prediction processing"""
        # Process multiple records efficiently
        pass
```

### **🤖 ModelService**
**Location**: `backend/services/model_service.py`
**Purpose**: Model management and AI folder coordination

```python
class ModelService:
    def __init__(self):
        self.ai_integration = AIIntegration()
        self.loaded_models = {}
    
    async def get_model(self, model_name: str):
        """Get model from AI folder"""
        if model_name not in self.loaded_models:
            model_path = f"../../AI/model/week1_2_results/model_comparison/best_models/{model_name}_best_model.joblib"
            self.loaded_models[model_name] = await self.ai_integration.load_model(model_path)
        
        return self.loaded_models[model_name]
    
    async def get_model_info(self, model_name: str):
        """Get model information from AI results"""
        return await self.ai_integration.get_model_metrics(model_name)
```

### **🔍 InterpretabilityService**
**Location**: `backend/services/interpretability_service.py`
**Purpose**: SHAP analysis coordination

```python
class InterpretabilityService:
    def __init__(self):
        self.ai_integration = AIIntegration()
    
    async def explain(self, model, features, prediction):
        """Generate SHAP explanations"""
        return await self.ai_integration.get_shap_explanation(model, features, prediction)
```

### **📊 MonitoringService**
**Location**: `backend/services/monitoring_service.py`
**Purpose**: Performance tracking and analytics

```python
class MonitoringService:
    async def track_prediction(self, prediction_data):
        """Track prediction metrics"""
        # Store in database for analytics
        pass
    
    async def get_performance_metrics(self, start_date, end_date):
        """Get performance analytics"""
        # Query database for metrics
        pass
```

---

## 🔗 **AI Folder Integration**

### **🎯 AIIntegration Utility**
**Location**: `backend/utils/ai_integration.py`
**Purpose**: Direct coordination with AI folder components

```python
import sys
import os
import joblib
import pandas as pd
import numpy as np

# Add AI model path to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), "../../AI/model"))

from utils.data_loader import load_production_features, prepare_model_data
from interpretability.shap_analysis import ModelInterpreter

class AIIntegration:
    def __init__(self):
        self.model_path = "../../AI/model/week1_2_results/model_comparison/best_models"
        self.data_path = "../../AI/Water-Usage-Dataset/processed/datasets"
        self.production_features = self._load_production_features()
    
    def _load_production_features(self):
        """Load production features from AI folder"""
        return load_production_features()
    
    async def load_model(self, model_path: str):
        """Load trained model from AI folder"""
        return joblib.load(model_path)
    
    async def preprocess_features(self, raw_features: dict):
        """Preprocess features using AI pipeline"""
        # Convert to DataFrame
        df = pd.DataFrame([raw_features])
        
        # Apply AI preprocessing pipeline
        processed_df = prepare_model_data(df, self.production_features)
        
        return processed_df.iloc[0].to_dict()
    
    async def predict(self, model, features: dict):
        """Make prediction using AI model"""
        # Convert features to array
        feature_array = np.array(list(features.values())).reshape(1, -1)
        
        # Make prediction
        prediction = model.predict(feature_array)[0]
        
        return float(prediction)
    
    async def get_shap_explanation(self, model, features: dict, prediction: float):
        """Get SHAP explanation from AI interpretability"""
        # Create interpreter
        interpreter = ModelInterpreter(model, pd.DataFrame([features]))
        
        # Generate explanation
        explanation = interpreter.explain_instance(features)
        
        return explanation
    
    async def get_model_metrics(self, model_name: str):
        """Get model performance from AI results"""
        results_path = "../../AI/model/week1_2_results/final_report.json"
        
        with open(results_path, 'r') as f:
            results = json.load(f)
        
        return results["results"]["model_comparison"]["results"][model_name]
```

---

## 🗄️ **Database Schema**

### **📊 Prediction Table**
```sql
CREATE TABLE predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    model_name VARCHAR(50) NOT NULL,
    features JSONB NOT NULL,
    prediction DECIMAL(10,4) NOT NULL,
    confidence DECIMAL(10,10) NOT NULL,
    interpretability JSONB,
    processing_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### **🤖 Model Metrics Table**
```sql
CREATE TABLE model_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_name VARCHAR(50) NOT NULL,
    accuracy DECIMAL(10,10) NOT NULL,
    rmse DECIMAL(10,10) NOT NULL,
    mae DECIMAL(10,10) NOT NULL,
    training_time_seconds DECIMAL(10,4),
    features_count INTEGER,
    model_size_mb DECIMAL(10,4),
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### **👥 Users Table**
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    predictions_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

---

## 🚀 **Deployment Configuration**

### **🐳 Docker Configuration**
**Location**: `backend/Dockerfile`

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### **🐙 Docker Compose**
**Location**: `backend/docker-compose.yml`

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/water_usage
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
    volumes:
      - ../AI:/app/AI:ro  # Mount AI folder as read-only

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=water_usage
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

---

## 📋 **Requirements & Dependencies**

### **📦 Python Requirements**
**Location**: `backend/requirements.txt`

```txt
# FastAPI and ASGI server
fastapi==0.104.1
uvicorn[standard]==0.24.0

# Database
sqlalchemy==2.0.23
asyncpg==0.29.0
alembic==1.12.1

# Redis
redis==5.0.1
aioredis==2.0.1

# Authentication
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6

# Data processing
pandas==2.1.3
numpy==1.25.2
scikit-learn==1.3.2

# AI/ML dependencies (matching AI folder)
xgboost==2.0.2
lightgbm==4.1.0
shap==0.42.1
optuna==3.4.0
joblib==1.3.2

# Monitoring and logging
prometheus-client==0.19.0
structlog==23.2.0

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2

# Development
black==23.11.0
isort==5.12.0
flake8==6.1.0
```

---

## 🔧 **Configuration**

### **⚙️ Environment Variables**
**Location**: `backend/.env.example`

```env
# Application
APP_NAME=Water Usage Prediction API
APP_VERSION=1.0.0
DEBUG=false

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/water_usage

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI Integration
AI_MODEL_PATH=../AI/model/week1_2_results/model_comparison/best_models
AI_DATA_PATH=../AI/Water-Usage-Dataset/processed/datasets

# Monitoring
PROMETHEUS_PORT=9090
LOG_LEVEL=INFO

# Performance
MAX_BATCH_SIZE=1000
PREDICTION_TIMEOUT_SECONDS=30
CACHE_TTL_SECONDS=3600
```

---

## 🎯 **Implementation Priority**

### **🚀 Phase 1: Core API (Week 1)**
1. **Basic FastAPI setup**
2. **Single prediction endpoint**
3. **AI folder integration**
4. **Basic health checks**

### **📊 Phase 2: Enhanced Features (Week 2)**
1. **Batch predictions**
2. **Model management endpoints**
3. **Basic analytics**
4. **Database integration**

### **🔍 Phase 3: Advanced Features (Week 3)**
1. **SHAP interpretability**
2. **Advanced analytics**
3. **User authentication**
4. **Monitoring dashboard**

### **🚀 Phase 4: Production Ready (Week 4)**
1. **Performance optimization**
2. **Caching implementation**
3. **Load testing**
4. **Documentation**

---

## 🎯 **Success Metrics**

### **📈 Performance Targets:**
- **API Response Time**: < 50ms for single predictions
- **Batch Processing**: < 1s for 1000 predictions
- **Uptime**: 99.9% availability
- **Error Rate**: < 0.1%

### **🔧 Integration Success:**
- **AI Model Loading**: < 1s startup time
- **Feature Processing**: < 10ms per record
- **SHAP Analysis**: < 500ms per explanation
- **Model Accuracy**: Maintain 99.999% from AI folder

---

## 🎉 **Conclusion**

This backend architecture provides a comprehensive REST API that seamlessly integrates with the AI folder's ML models and utilities. The design prioritizes:

- **Performance**: Fast prediction responses
- **Scalability**: Batch processing capabilities
- **Maintainability**: Clean service architecture
- **Monitoring**: Comprehensive analytics
- **Integration**: Seamless AI folder coordination

The backend will serve as the bridge between the frontend application and the sophisticated ML models developed in the AI folder, providing a robust foundation for the water usage prediction system.

---

*Backend Architecture Plan v1.0*  
*Water Usage Prediction System*  
*February 2026*
