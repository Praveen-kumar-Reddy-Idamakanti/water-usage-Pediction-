import React, { useState, useEffect } from 'react';
import { analyticsApi } from '../services/analytics';
import MetricCard from '../components/ui/MetricCard';
import { formatLocalTime } from '../utils/formatters';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';

const Analytics: React.FC = () => {
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [performanceData, setPerformanceData] = useState<any>(null);
  const [usageData, setUsageData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadAnalyticsData();
  }, []);

  const loadAnalyticsData = async () => {
    try {
      setLoading(true);
      const [dashboard, performance, usage] = await Promise.all([
        analyticsApi.getDashboard(),
        analyticsApi.getPerformance(),
        analyticsApi.getUsage(),
      ]);

      setDashboardData(dashboard.data);
      setPerformanceData(performance.data);
      setUsageData(usage.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load analytics');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
          <p className="text-gray-600 mt-2">Loading analytics data...</p>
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
          <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
          <p className="text-gray-600 mt-2">Error loading analytics</p>
        </div>
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <h2 className="text-red-800 text-lg font-semibold">Error</h2>
          <p className="text-red-600">{error}</p>
        </div>
      </div>
    );
  }

  // Prepare chart data
  const hourlyUsageData = Object.entries(dashboardData?.hourly_usage_24h || {})
    .map(([hour, count]) => ({
      hour: `${hour}:00`,
      predictions: count,
    }))
    .sort((a, b) => parseInt(a.hour) - parseInt(b.hour));

  const modelUsageData = Object.entries(usageData?.models_usage || {})
    .map(([model, count]) => ({
      model,
      count,
      percentage: ((count / usageData.total_requests) * 100).toFixed(1),
    }));

  const dailyBreakdownData = usageData?.daily_breakdown || [];

  const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-600 mt-2">System performance and usage analytics</p>
      </div>

      {/* Overview Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard
          title="Total Predictions"
          value={dashboardData?.overview?.total_predictions || 0}
          change={0}
          changeType="increase"
        />
        <MetricCard
          title="Success Rate"
          value={`${(dashboardData?.overview?.success_rate || 0).toFixed(1)}%`}
          change={0}
          changeType="increase"
        />
        <MetricCard
          title="Active Models"
          value={dashboardData?.overview?.active_models || 0}
          change={0}
          changeType="increase"
        />
        <MetricCard
          title="Avg Response Time"
          value={`${(usageData?.average_response_time_ms || 0).toFixed(0)}ms`}
          change={0}
          changeType="decrease"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Hourly Usage Chart */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">24-Hour Usage Pattern</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={hourlyUsageData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="hour" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line 
                type="monotone" 
                dataKey="predictions" 
                stroke="#3b82f6" 
                strokeWidth={2}
                name="Predictions"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Model Usage Pie Chart */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Model Usage Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={modelUsageData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ model, percentage }) => `${model}: ${percentage}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="count"
              >
                {modelUsageData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Daily Breakdown */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Daily Usage Trend</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={dailyBreakdownData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="count" fill="#10b981" name="Predictions" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Top Models Performance */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Top Models</h2>
          <div className="space-y-3">
            {dashboardData?.top_models?.map((model: any, index: number) => (
              <div key={model.name} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className={`w-3 h-3 rounded-full`} style={{ backgroundColor: COLORS[index % COLORS.length] }} />
                  <span className="font-medium">{model.name}</span>
                </div>
                <div className="text-right">
                  <div className="text-sm font-medium">{(model.accuracy * 100).toFixed(2)}% accuracy</div>
                  <div className="text-xs text-gray-600">{model.predictions} predictions</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Performance Details */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Performance Metrics</h2>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">Total Predictions:</span>
              <span className="font-medium">{performanceData?.model_performance?.total_predictions || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Successful Predictions:</span>
              <span className="font-medium text-green-600">{performanceData?.model_performance?.successful_predictions || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Average Confidence:</span>
              <span className="font-medium">{((performanceData?.model_performance?.average_confidence || 0) * 100).toFixed(2)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Error Rate:</span>
              <span className="font-medium text-red-600">{((performanceData?.model_performance?.error_rate || 0) * 100).toFixed(2)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Avg Processing Time:</span>
              <span className="font-medium">{(performanceData?.model_performance?.processing_time_avg_ms || 0).toFixed(2)}ms</span>
            </div>
          </div>
        </div>

        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Usage Statistics</h2>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">Total Requests:</span>
              <span className="font-medium">{usageData?.total_requests || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Successful Requests:</span>
              <span className="font-medium text-green-600">{usageData?.successful_requests || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Failed Requests:</span>
              <span className="font-medium text-red-600">{usageData?.failed_requests || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Success Rate:</span>
              <span className="font-medium text-green-600">{(usageData?.success_rate || 0).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Period:</span>
              <span className="font-medium">{usageData?.period_days || 0} days</span>
            </div>
          </div>
        </div>
      </div>

      {/* Last Updated */}
      <div className="text-center text-sm text-gray-500">
        Last updated: {dashboardData?.last_updated ? formatLocalTime(dashboardData.last_updated) : 'Unknown'}
      </div>
    </div>
  );
};

export default Analytics;
