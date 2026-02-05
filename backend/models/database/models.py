"""
Database Models - SQLAlchemy Models for SQLite
"""

from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

# Create base class for models
Base = declarative_base()


class Prediction(Base):
    """Prediction model for storing water usage predictions"""
    __tablename__ = "predictions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=True)  # Optional user ID
    model_name = Column(String(50), nullable=False)
    features = Column(Text, nullable=False)  # JSON string of features
    prediction = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    interpretability = Column(Text, nullable=True)  # JSON string of SHAP analysis
    processing_time_ms = Column(Integer, nullable=False)
    status = Column(String(20), default="success")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "model_name": self.model_name,
            "features": self.features,
            "prediction": self.prediction,
            "confidence": self.confidence,
            "interpretability": self.interpretability,
            "processing_time_ms": self.processing_time_ms,
            "status": self.status,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class ModelMetrics(Base):
    """Model metrics for tracking model performance"""
    __tablename__ = "model_metrics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    model_name = Column(String(50), nullable=False, unique=True)
    accuracy = Column(Float, nullable=False)
    rmse = Column(Float, nullable=False)
    mae = Column(Float, nullable=False)
    training_time_seconds = Column(Float, nullable=False)
    features_count = Column(Integer, nullable=False)
    model_size_mb = Column(Float, nullable=False)
    status = Column(String(20), default="active")
    validation_metrics = Column(Text, nullable=True)  # JSON string
    test_metrics = Column(Text, nullable=True)  # JSON string
    hyperparameters = Column(Text, nullable=True)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "model_name": self.model_name,
            "accuracy": self.accuracy,
            "rmse": self.rmse,
            "mae": self.mae,
            "training_time_seconds": self.training_time_seconds,
            "features_count": self.features_count,
            "model_size_mb": self.model_size_mb,
            "status": self.status,
            "validation_metrics": self.validation_metrics,
            "test_metrics": self.test_metrics,
            "hyperparameters": self.hyperparameters,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class User(Base):
    """User model for authentication and tracking"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    predictions_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "is_active": self.is_active,
            "predictions_count": self.predictions_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


# Database connection
DATABASE_URL = "sqlite:///./water_usage_predictions.db"

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite specific
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)


def drop_tables():
    """Drop all database tables"""
    Base.metadata.drop_all(bind=engine)
