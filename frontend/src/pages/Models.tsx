import React, { useState, useEffect } from 'react';
import { modelsApi } from '../services/predictions';
import MetricCard from '../components/ui/MetricCard';

const Models: React.FC = () => {
  const [models, setModels] = useState<any[]>([]);
  const [selectedModel, setSelectedModel] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadModels();
  }, []);

  const loadModels = async () => {
    try {
      setLoading(true);
      const response = await modelsApi.getModels();
      setModels(response.data.models || []);
      if (response.data.models?.length > 0) {
        setSelectedModel(response.data.models[0]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load models');
    } finally {
      setLoading(false);
    }
  };

  const handleModelSelect = async (model: any) => {
    try {
      const response = await modelsApi.getModel(model.model_name);
      setSelectedModel(response.data);
    } catch (err) {
      console.error('Failed to load model details:', err);
    }
  };

  const formatMetrics = (metricsString: string) => {
    try {
      return JSON.parse(metricsString);
    } catch {
      return {};
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Models</h1>
          <p className="text-gray-600 mt-2">Loading ML models...</p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[...Array(4)].map((_, i) => (
            <MetricCard key={i} title="Loading" value="..." loading />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Models</h1>
          <p className="text-gray-600 mt-2">Error loading models</p>
        </div>
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <h2 className="text-red-800 text-lg font-semibold">Error</h2>
          <p className="text-red-600">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">ML Models</h1>
        <p className="text-gray-600 mt-2">View and compare water usage prediction models</p>
      </div>

      {/* Models Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {models.map((model) => (
          <div
            key={model.id}
            className={`card cursor-pointer transition-all duration-200 hover:shadow-md ${
              selectedModel?.id === model.id ? 'ring-2 ring-blue-500' : ''
            }`}
            onClick={() => handleModelSelect(model)}
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">{model.model_name}</h3>
              <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                model.status === 'active' 
                  ? 'bg-green-100 text-green-800' 
                  : 'bg-gray-100 text-gray-800'
              }`}>
                {model.status}
              </span>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-gray-600">Accuracy:</span>
                <span className="font-medium">{(model.accuracy * 100).toFixed(4)}%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">RMSE:</span>
                <span className="font-medium">{model.rmse.toFixed(6)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">MAE:</span>
                <span className="font-medium">{model.mae.toFixed(6)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Features:</span>
                <span className="font-medium">{model.features_count}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Selected Model Details */}
      {selectedModel && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Model Performance */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Performance Metrics</h2>
            
            <div className="space-y-4">
              <MetricCard
                title="Accuracy"
                value={`${(selectedModel.accuracy * 100).toFixed(4)}%`}
                change={0}
                changeType="increase"
              />
              
              <MetricCard
                title="RMSE"
                value={selectedModel.rmse.toFixed(6)}
                change={0}
                changeType="decrease"
              />
              
              <MetricCard
                title="MAE"
                value={selectedModel.mae.toFixed(6)}
                change={0}
                changeType="decrease"
              />
              
              <MetricCard
                title="Training Time"
                value={`${selectedModel.training_time_seconds.toFixed(2)}s`}
                change={0}
                changeType="decrease"
              />
            </div>
          </div>

          {/* Model Information */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Model Information</h2>
            
            <div className="space-y-4">
              <div className="space-y-2">
                <h3 className="text-sm font-medium text-gray-700">Basic Info</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Model ID:</span>
                    <span className="font-mono text-xs">{selectedModel.id}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Name:</span>
                    <span className="font-medium">{selectedModel.model_name}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Status:</span>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      selectedModel.status === 'active' 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-gray-100 text-gray-800'
                    }`}>
                      {selectedModel.status}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Features Count:</span>
                    <span>{selectedModel.features_count}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Model Size:</span>
                    <span>{selectedModel.model_size_mb} MB</span>
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <h3 className="text-sm font-medium text-gray-700">Timing</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Created:</span>
                    <span>{new Date(selectedModel.created_at).toLocaleString()}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Updated:</span>
                    <span>{new Date(selectedModel.updated_at).toLocaleString()}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Validation Metrics */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Validation Metrics</h2>
            
            <div className="space-y-3">
              {Object.entries(formatMetrics(selectedModel.validation_metrics)).map(([key, value]) => (
                <div key={key} className="flex justify-between text-sm">
                  <span className="text-gray-600 capitalize">{key.replace(/_/g, ' ')}:</span>
                  <span className="font-medium">
                    {typeof value === 'number' ? value.toFixed(6) : String(value)}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Test Metrics */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Test Metrics</h2>
            
            <div className="space-y-3">
              {Object.entries(formatMetrics(selectedModel.test_metrics)).map(([key, value]) => (
                <div key={key} className="flex justify-between text-sm">
                  <span className="text-gray-600 capitalize">{key.replace(/_/g, ' ')}:</span>
                  <span className="font-medium">
                    {typeof value === 'number' ? value.toFixed(6) : String(value)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Models;
