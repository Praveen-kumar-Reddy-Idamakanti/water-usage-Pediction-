import React, { useState } from 'react';
import { predictionsApi } from '../services/predictions';
import { modelsApi } from '../services/predictions';
import MetricCard from '../components/ui/MetricCard';
import { formatLocalTime } from '../utils/formatters';

const Predictions: React.FC = () => {
  const [features, setFeatures] = useState<Record<string, number>>({});
  const [selectedModel, setSelectedModel] = useState<string>('ridge');
  const [models, setModels] = useState<any[]>([]);
  const [prediction, setPrediction] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Sample feature fields based on backend data
  const featureFields = [
    { key: 'TOTAL', label: 'Total Water Usage', placeholder: '150.5' },
    { key: 'Class_StFaucet', label: 'Standard Faucet Usage', placeholder: '25.3' },
    { key: 'Class_StToilet', label: 'Standard Toilet Usage', placeholder: '45.7' },
    { key: 'Class_StShower', label: 'Standard Shower Usage', placeholder: '78.2' },
    { key: 'Class_HEClothesWasher', label: 'HE Clothes Washer', placeholder: '12.1' },
    { key: 'Class_StDishWasher', label: 'Standard Dishwasher', placeholder: '8.9' },
    { key: 'usage_std', label: 'Usage Standard Deviation', placeholder: '15.2' },
    { key: 'usage_variance', label: 'Usage Variance', placeholder: '231.4' },
    { key: 'max_appliance_usage', label: 'Max Appliance Usage', placeholder: '78.2' },
    { key: 'active_appliances', label: 'Active Appliances', placeholder: '3' },
    { key: 'usage_intensity', label: 'Usage Intensity', placeholder: '0.65' },
    { key: 'usage_concentration', label: 'Usage Concentration', placeholder: '0.42' },
    { key: 'bathroom_interaction', label: 'Bathroom Interaction', placeholder: '0.78' },
    { key: 'kitchen_interaction', label: 'Kitchen Interaction', placeholder: '0.23' },
    { key: 'anomaly_label', label: 'Anomaly Label', placeholder: '0' },
    { key: 'is_anomaly', label: 'Is Anomaly', placeholder: '0' },
  ];

  React.useEffect(() => {
    loadModels();
  }, []);

  const loadModels = async () => {
    try {
      const response = await modelsApi.getModels();
      setModels(response.data.models || []);
    } catch (err) {
      console.error('Failed to load models:', err);
    }
  };

  const handleFeatureChange = (key: string, value: string) => {
    const numValue = parseFloat(value);
    if (!isNaN(numValue)) {
      setFeatures(prev => ({ ...prev, [key]: numValue }));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const response = await predictionsApi.predictSingle({
        features,
        model_type: selectedModel,
      });
      setPrediction(response.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Prediction failed');
    } finally {
      setLoading(false);
    }
  };

  const loadSampleFeatures = async () => {
    try {
      const response = await predictionsApi.getSampleFeatures();
      setFeatures(response.data.features);
      setError(null); // Clear any previous errors
      setSuccessMessage('Sample features loaded successfully!');
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccessMessage(null), 3000);
    } catch (err) {
      console.error('Failed to load sample features:', err);
      setError('Failed to load sample features. Please try again.');
      setSuccessMessage(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Predictions</h1>
        <p className="text-gray-600 mt-2">Make water usage predictions with ML models</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Prediction Form */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Single Prediction</h2>
          
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Model Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Model
              </label>
              <select
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
                className="input-field"
              >
                {models.map((model) => (
                  <option key={model.id} value={model.model_name}>
                    {model.model_name} (Accuracy: {(model.accuracy * 100).toFixed(2)}%)
                  </option>
                ))}
              </select>
            </div>

            {/* Feature Inputs */}
            <div className="grid grid-cols-2 gap-4 max-h-96 overflow-y-auto">
              {featureFields.map((field) => (
                <div key={field.key}>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    {field.label}
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    placeholder={field.placeholder}
                    value={features[field.key] || ''}
                    onChange={(e) => handleFeatureChange(field.key, e.target.value)}
                    className="input-field"
                  />
                </div>
              ))}
            </div>

            {/* Action Buttons */}
            <div className="flex space-x-3">
              <button
                type="submit"
                disabled={loading || Object.keys(features).length === 0}
                className="btn btn-primary flex-1"
              >
                {loading ? 'Predicting...' : 'Make Prediction'}
              </button>
              <button
                type="button"
                onClick={loadSampleFeatures}
                className="btn btn-secondary"
              >
                Load Sample
              </button>
            </div>
          </form>

          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
              <p className="text-red-600 text-sm">{error}</p>
            </div>
          )}

          {successMessage && (
            <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-md">
              <p className="text-green-600 text-sm">{successMessage}</p>
            </div>
          )}
        </div>

        {/* Results */}
        <div className="space-y-6">
          {prediction ? (
            <div className="card">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Prediction Results</h2>
              
              <div className="space-y-4">
                <MetricCard
                  title="Predicted Usage"
                  value={`${prediction.prediction.toFixed(2)} L`}
                  change={0}
                  changeType="increase"
                />
                
                <MetricCard
                  title="Confidence"
                  value={`${(prediction.confidence * 100).toFixed(2)}%`}
                  change={0}
                  changeType="increase"
                />
                
                <MetricCard
                  title="Model Used"
                  value={prediction.model_used}
                  change={0}
                  changeType="increase"
                />
                
                <MetricCard
                  title="Processing Time"
                  value={`${prediction.processing_time_ms.toFixed(2)} ms`}
                  change={0}
                  changeType="decrease"
                />

                <div className="pt-4 border-t border-gray-200">
                  <h3 className="text-sm font-medium text-gray-700 mb-2">Details</h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Prediction ID:</span>
                      <span className="font-mono text-xs">{prediction.prediction_id}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Timestamp:</span>
                      <span>{formatLocalTime(prediction.timestamp)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Features Processed:</span>
                      <span>{prediction.features_processed}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Status:</span>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        prediction.status === 'success' 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {prediction.status}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="card">
              <div className="text-center py-8">
                <h3 className="text-lg font-medium text-gray-900 mb-2">No Prediction Yet</h3>
                <p className="text-gray-600">Fill in the features and click "Make Prediction" to see results</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Predictions;
