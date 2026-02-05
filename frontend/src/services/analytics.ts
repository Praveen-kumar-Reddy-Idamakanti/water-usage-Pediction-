import { api } from './api';

// Analytics API
export const analyticsApi = {
  // Dashboard Overview
  getDashboard: () => api.get<any>('/api/v1/analytics/dashboard'),
  
  // Performance Analytics
  getPerformance: (startDate?: string, endDate?: string, model?: string) => {
    const params = new URLSearchParams();
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    if (model) params.append('model', model);
    const queryString = params.toString();
    return api.get<any>(
      `/api/v1/analytics/performance${queryString ? `?${queryString}` : ''}`
    );
  },
  
  // Usage Analytics
  getUsage: () => api.get<any>('/api/v1/analytics/usage'),
  
  // Models Summary
  getModelsSummary: () => api.get<any>('/api/v1/analytics/models/summary'),
};

export default analyticsApi;
