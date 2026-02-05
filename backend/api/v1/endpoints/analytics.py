"""
Analytics Endpoints
API endpoints for analytics and insights
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from models.database.models import Prediction, ModelMetrics, get_db

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/performance")
async def get_performance_analytics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    model: Optional[str] = None,
    db=Depends(get_db)
):
    """
    Get model performance analytics
    
    Args:
        start_date: Start date for analytics (YYYY-MM-DD)
        end_date: End date for analytics (YYYY-MM-DD)
        model: Filter by model name
        db: Database session
        
    Returns:
        Performance analytics data
    """
    try:
        # Parse dates
        if start_date:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        else:
            start_dt = datetime.utcnow() - timedelta(days=7)
        
        if end_date:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        else:
            end_dt = datetime.utcnow()
        
        # Build query
        query = db.query(Prediction).filter(
            Prediction.created_at >= start_dt,
            Prediction.created_at <= end_dt
        )
        
        if model:
            query = query.filter(Prediction.model_name == model)
        
        predictions = query.all()
        
        if not predictions:
            return {
                "period": {
                    "start_date": start_dt.isoformat(),
                    "end_date": end_dt.isoformat()
                },
                "model_performance": {
                    "total_predictions": 0,
                    "average_confidence": 0.0,
                    "processing_time_avg_ms": 0.0,
                    "error_rate": 0.0
                },
                "usage_patterns": {
                    "peak_hours": [],
                    "daily_predictions": [],
                    "feature_correlations": {}
                }
            }
        
        # Calculate metrics
        total_predictions = len(predictions)
        successful_predictions = [p for p in predictions if p.status == "success"]
        average_confidence = sum(p.confidence for p in successful_predictions) / len(successful_predictions) if successful_predictions else 0
        processing_time_avg = sum(p.processing_time_ms for p in successful_predictions) / len(successful_predictions) if successful_predictions else 0
        error_rate = (total_predictions - len(successful_predictions)) / total_predictions if total_predictions > 0 else 0
        
        # Analyze usage patterns by hour
        hourly_counts = {}
        daily_counts = {}
        
        for pred in predictions:
            hour = pred.created_at.hour
            day = pred.created_at.date().isoformat()
            
            hourly_counts[hour] = hourly_counts.get(hour, 0) + 1
            daily_counts[day] = daily_counts.get(day, 0) + 1
        
        # Find peak hours
        peak_hours = sorted(hourly_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        peak_hours = [hour for hour, count in peak_hours]
        
        # Get daily predictions
        daily_predictions = [
            {"date": day, "count": count} 
            for day, count in sorted(daily_counts.items())
        ]
        
        return {
            "period": {
                "start_date": start_dt.isoformat(),
                "end_date": end_dt.isoformat()
            },
            "model_performance": {
                "total_predictions": total_predictions,
                "successful_predictions": len(successful_predictions),
                "average_confidence": round(average_confidence, 4),
                "processing_time_avg_ms": round(processing_time_avg, 2),
                "error_rate": round(error_rate, 4)
            },
            "usage_patterns": {
                "peak_hours": peak_hours,
                "daily_predictions": daily_predictions,
                "total_days": len(daily_counts)
            },
            "model_filter": model
        }
        
    except Exception as e:
        logger.error(f"Error getting performance analytics: {e}")
        raise HTTPException(status_code=500, detail="Failed to get performance analytics")


@router.get("/usage")
async def get_usage_analytics(db=Depends(get_db)):
    """
    Get API usage statistics
    
    Args:
        db: Database session
        
    Returns:
        Usage statistics
    """
    try:
        # Get total predictions
        total_predictions = db.query(Prediction).count()
        
        # Get successful predictions
        successful_predictions = db.query(Prediction).filter(
            Prediction.status == "success"
        ).count()
        
        # Get predictions by model
        model_usage = {}
        models = db.query(Prediction.model_name).distinct().all()
        
        for (model_name,) in models:
            count = db.query(Prediction).filter(
                Prediction.model_name == model_name
            ).count()
            model_usage[model_name] = count
        
        # Get daily breakdown for last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        daily_breakdown = {}
        
        daily_predictions = db.query(Prediction).filter(
            Prediction.created_at >= thirty_days_ago
        ).all()
        
        for pred in daily_predictions:
            day = pred.created_at.date().isoformat()
            daily_breakdown[day] = daily_breakdown.get(day, 0) + 1
        
        # Calculate average response time
        successful_preds = db.query(Prediction).filter(
            Prediction.status == "success"
        ).all()
        
        avg_response_time = sum(p.processing_time_ms for p in successful_preds) / len(successful_preds) if successful_preds else 0
        
        return {
            "total_requests": total_predictions,
            "successful_requests": successful_predictions,
            "failed_requests": total_predictions - successful_predictions,
            "average_response_time_ms": round(avg_response_time, 2),
            "success_rate": round(successful_predictions / total_predictions * 100, 2) if total_predictions > 0 else 0,
            "models_usage": model_usage,
            "daily_breakdown": [
                {"date": date, "count": count} 
                for date, count in sorted(daily_breakdown.items())
            ],
            "period_days": 30
        }
        
    except Exception as e:
        logger.error(f"Error getting usage analytics: {e}")
        raise HTTPException(status_code=500, detail="Failed to get usage analytics")


@router.get("/models/summary")
async def get_models_summary(db=Depends(get_db)):
    """
    Get models summary with performance metrics
    
    Args:
        db: Database session
        
    Returns:
        Models summary
    """
    try:
        # Get all models from database
        models = db.query(ModelMetrics).all()
        
        if not models:
            return {
                "total_models": 0,
                "models": [],
                "average_accuracy": 0.0,
                "best_model": None
            }
        
        # Sort models by accuracy
        models_data = []
        for model in models:
            # Get prediction count for this model
            prediction_count = db.query(Prediction).filter(
                Prediction.model_name == model.model_name
            ).count()
            
            models_data.append({
                "name": model.model_name,
                "accuracy": model.accuracy,
                "rmse": model.rmse,
                "mae": model.mae,
                "status": model.status,
                "prediction_count": prediction_count,
                "training_time_seconds": model.training_time_seconds,
                "features_count": model.features_count,
                "created_at": model.created_at.isoformat() if model.created_at else None
            })
        
        # Sort by accuracy
        models_data.sort(key=lambda x: x["accuracy"], reverse=True)
        
        # Calculate averages
        average_accuracy = sum(m["accuracy"] for m in models_data) / len(models_data)
        best_model = models_data[0] if models_data else None
        
        return {
            "total_models": len(models_data),
            "models": models_data,
            "average_accuracy": round(average_accuracy, 4),
            "best_model": best_model,
            "active_models": len([m for m in models_data if m["status"] == "active"])
        }
        
    except Exception as e:
        logger.error(f"Error getting models summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to get models summary")


@router.get("/dashboard")
async def get_dashboard_data(db=Depends(get_db)):
    """
    Get dashboard data with key metrics
    
    Args:
        db: Database session
        
    Returns:
        Dashboard data
    """
    try:
        # Get key metrics
        total_predictions = db.query(Prediction).count()
        successful_predictions = db.query(Prediction).filter(
            Prediction.status == "success"
        ).count()
        
        total_models = db.query(ModelMetrics).count()
        active_models = db.query(ModelMetrics).filter(
            ModelMetrics.status == "active"
        ).count()
        
        # Get recent predictions (last 24 hours)
        yesterday = datetime.utcnow() - timedelta(days=1)
        recent_predictions = db.query(Prediction).filter(
            Prediction.created_at >= yesterday
        ).count()
        
        # Get top performing models
        models = db.query(ModelMetrics).order_by(
            ModelMetrics.accuracy.desc()
        ).limit(5).all()
        
        top_models = [
            {
                "name": model.model_name,
                "accuracy": model.accuracy,
                "predictions": db.query(Prediction).filter(
                    Prediction.model_name == model.model_name
                ).count()
            }
            for model in models
        ]
        
        # Get hourly usage for last 24 hours
        hourly_usage = {}
        for i in range(24):
            hour = (datetime.utcnow() - timedelta(hours=i)).hour
            hourly_usage[hour] = 0
        
        recent_preds = db.query(Prediction).filter(
            Prediction.created_at >= yesterday
        ).all()
        
        for pred in recent_preds:
            hour = pred.created_at.hour
            if hour in hourly_usage:
                hourly_usage[hour] += 1
        
        return {
            "overview": {
                "total_predictions": total_predictions,
                "successful_predictions": successful_predictions,
                "success_rate": round(successful_predictions / total_predictions * 100, 2) if total_predictions > 0 else 0,
                "total_models": total_models,
                "active_models": active_models,
                "recent_predictions_24h": recent_predictions
            },
            "top_models": top_models,
            "hourly_usage_24h": hourly_usage,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        raise HTTPException(status_code=500, detail="Failed to get dashboard data")
