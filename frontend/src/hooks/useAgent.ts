import { useState, useEffect, useCallback } from 'react';
import { agentsApi } from '../api/agents';
import { AgentStatus, AgentActivity } from '../types';

export const useAgent = (pollInterval = 30000) => {
  const [status, setStatus] = useState<AgentStatus | null>(null);
  const [activity, setActivity] = useState<AgentActivity[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAgentData = useCallback(async () => {
    try {
      const [sRes, aRes] = await Promise.all([
        agentsApi.getStatus(),
        agentsApi.getActivity(50),
      ]);
      setStatus(sRes);
      setActivity(aRes);
      setError(null);
    } catch (err: any) {
      setError(err?.message || 'Failed to fetch agent status.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAgentData();
    if (pollInterval > 0) {
      const interval = setInterval(fetchAgentData, pollInterval);
      return () => clearInterval(interval);
    }
  }, [fetchAgentData, pollInterval]);

  return { status, activity, loading, error, refetch: fetchAgentData };
};
