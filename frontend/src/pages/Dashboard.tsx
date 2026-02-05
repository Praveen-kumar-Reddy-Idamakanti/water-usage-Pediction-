import React from 'react';
import { useHealth } from '../hooks/useHealth';
import MetricCard from '../components/ui/MetricCard';
import { Link } from 'react-router-dom';
import { formatLocalTime } from '../utils/formatters';

const Dashboard: React.FC = () => {
  const { health, loading, error } = useHealth();

  if (loading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-2">Loading system status...</p>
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
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-2">System error</p>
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
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Monitor your water usage prediction system</p>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard
          title="System Status"
          value={health?.status || 'Unknown'}
          change={0}
          changeType="increase"
        />
        <MetricCard
          title="API Mode"
          value={health?.mode || 'Unknown'}
          change={0}
          changeType="increase"
        />
        <MetricCard
          title="Last Check"
          value={health?.timestamp ? formatLocalTime(health.timestamp) : 'Unknown'}
          change={0}
          changeType="increase"
        />
        <MetricCard
          title="Response Time"
          value="< 100ms"
          change={-5}
          changeType="decrease"
        />
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <Link to="/predictions" className="btn btn-primary w-full block text-center">
              Make Prediction
            </Link>
            <Link to="/models" className="btn btn-secondary w-full block text-center">
              View Models
            </Link>
            <Link to="/analytics" className="btn btn-secondary w-full block text-center">
              View Analytics
            </Link>
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">System Information</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-600">API Version:</span>
              <span className="font-medium">1.0.0</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Backend Status:</span>
              <span className={`font-medium ${
                health?.status === 'healthy' ? 'text-green-600' : 'text-red-600'
              }`}>
                {health?.status || 'Unknown'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Mode:</span>
              <span className="font-medium">{health?.mode || 'Unknown'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Last Updated:</span>
              <span className="font-medium">
                {health?.timestamp ? formatLocalTime(health.timestamp) : 'Unknown'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Link to="/predictions" className="card hover:shadow-md transition-shadow cursor-pointer">
          <div className="text-center">
            <h3 className="text-lg font-semibold text-gray-900">Predictions</h3>
            <p className="text-gray-600 text-sm mt-1">Make water usage predictions</p>
          </div>
        </Link>

        <Link to="/models" className="card hover:shadow-md transition-shadow cursor-pointer">
          <div className="text-center">
            <h3 className="text-lg font-semibold text-gray-900">Models</h3>
            <p className="text-gray-600 text-sm mt-1">View ML model details</p>
          </div>
        </Link>

        <Link to="/analytics" className="card hover:shadow-md transition-shadow cursor-pointer">
          <div className="text-center">
            <h3 className="text-lg font-semibold text-gray-900">Analytics</h3>
            <p className="text-gray-600 text-sm mt-1">System performance metrics</p>
          </div>
        </Link>

        <Link to="/history" className="card hover:shadow-md transition-shadow cursor-pointer">
          <div className="text-center">
            <h3 className="text-lg font-semibold text-gray-900">History</h3>
            <p className="text-gray-600 text-sm mt-1">Prediction history logs</p>
          </div>
        </Link>
      </div>
    </div>
  );
};

export default Dashboard;
