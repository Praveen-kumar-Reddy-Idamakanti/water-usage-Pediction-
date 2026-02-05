import { api } from './api';

// Models API
export const modelsApi = {
  getModels: () => api.get<any>('/api/v1/predictions/models'),
  getModel: (modelName: string) => api.get<any>(`/api/v1/predictions/models/${modelName}`),
};

// Predictions API
export const predictionsApi = {
  // Single Prediction
  predictSingle: (request: any) => 
    api.post<any>('/api/v1/predictions/single', request),
  
  // Batch Prediction
  predictBatch: (request: any) => 
    api.post<any>('/api/v1/predictions/batch', request),
  
  // Data Validation
  validateData: (request: any) => 
    api.post<any>('/api/v1/predictions/validate', request),
  
  // Get Sample Features
  getSampleFeatures: () => 
    api.get<any>('/api/v1/predictions/sample-features'),
  
  // Get Prediction History
  getHistory: (limit?: number, offset?: number) => {
    const params = new URLSearchParams();
    if (limit) params.append('limit', limit.toString());
    if (offset) params.append('offset', offset.toString());
    const queryString = params.toString();
    return api.get<any>(
      `/api/v1/predictions/history${queryString ? `?${queryString}` : ''}`
    );
  },
};

export default { modelsApi, predictionsApi };
