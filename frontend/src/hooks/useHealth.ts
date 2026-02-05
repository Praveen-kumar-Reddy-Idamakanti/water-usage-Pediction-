import { useState, useEffect } from 'react';
import { healthApi } from '../services/api';

// Inline type definition to avoid import issues
interface HealthResponse {
  status: string;
  timestamp: string;
  mode: "basic" | "full";
}

export const useHealth = () => {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const checkHealth = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await healthApi.getHealth();
      setHealth(response.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to check health');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkHealth();
    
    // Check health every 30 seconds
    const interval = setInterval(checkHealth, 30000);
    
    return () => clearInterval(interval);
  }, []);

  return {
    health,
    loading,
    error,
    refetch: checkHealth,
  };
};
