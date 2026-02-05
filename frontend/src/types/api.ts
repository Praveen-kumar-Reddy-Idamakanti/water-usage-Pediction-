// API Types - Matching Backend Data Formats

export interface HealthResponse {
  status: string;
  timestamp: string;
  mode: "basic" | "full";
}

// Models Management
export interface ModelInfo {
  id: string;
  model_name: string;
  accuracy: number;
  rmse: number;
  mae: number;
  training_time_seconds: number;
  features_count: number;
  model_size_mb: number;
  status: string;
  validation_metrics: string; // JSON string
  test_metrics: string; // JSON string
  hyperparameters: string; // JSON string
  created_at: string;
  updated_at: string;
}

export interface ModelsListResponse {
  models: ModelInfo[];
  total_models: number;
}

// Predictions
export interface PredictionRequest {
  features: Record<string, any>;
  model_type?: string;
}

export interface PredictionResponse {
  prediction_id: string;
  prediction: number;
  confidence: number;
  model_used: string;
  processing_time_ms: number;
  timestamp: string;
  features_processed: number;
  status: string;
  error?: string;
}

export interface BatchPredictionRequest {
  records: Array<{
    record_id?: string;
    features: Record<string, any>;
  }>;
  model_type?: string;
}

export interface BatchPredictionResponse {
  batch_id: string;
  predictions: Array<{
    record_id: string;
    prediction: number;
    confidence: number;
    processing_time_ms: number;
  }>;
  total_processed: number;
  processing_time_ms: number;
  model_used: string;
  status: string;
  errors?: string[];
}

// Analytics
export interface DashboardResponse {
  overview: {
    total_predictions: number;
    successful_predictions: number;
    success_rate: number;
    total_models: number;
    active_models: number;
    recent_predictions_24h: number;
  };
  top_models: Array<{
    name: string;
    accuracy: number;
    predictions: number;
  }>;
  hourly_usage_24h: Record<string, number>;
  last_updated: string;
}

export interface PerformanceAnalytics {
  period: {
    start_date: string;
    end_date: string;
  };
  model_performance: {
    total_predictions: number;
    successful_predictions: number;
    average_confidence: number;
    processing_time_avg_ms: number;
    error_rate: number;
  };
  usage_patterns: {
    peak_hours: number[];
    daily_predictions: Array<{
      date: string;
      count: number;
    }>;
    total_days: number;
  };
  model_filter?: string;
}

export interface UsageAnalytics {
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  average_response_time_ms: number;
  success_rate: number;
  models_usage: Record<string, number>;
  daily_breakdown: Array<{
    date: string;
    count: number;
  }>;
  period_days: number;
}

// Data Validation
export interface DataValidationRequest {
  features: Record<string, any>;
  validation_level?: string;
}

export interface DataValidationResponse {
  is_valid: boolean;
  validation_errors: string[];
  warnings: string[];
  feature_statistics: {
    total_features: number;
    missing_values: number;
    outliers_detected: number;
    data_quality_score: number;
  };
}

// Sample Features
export interface SampleFeaturesResponse {
  description: string;
  features: Record<string, any>;
  note: string;
}

// Prediction History
export interface PredictionHistoryResponse {
  predictions: Array<{
    id: string;
    user_id?: string;
    model_name: string;
    features: string; // JSON string
    prediction: number;
    confidence: number;
    interpretability?: string;
    processing_time_ms: number;
    status: string;
    error_message?: string;
    created_at: string;
    updated_at: string;
  }>;
  total_count: number;
  page: number;
  page_size: number;
}

// Common Types
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  status: number;
}

export interface PaginationParams {
  limit?: number;
  offset?: number;
  page?: number;
}
