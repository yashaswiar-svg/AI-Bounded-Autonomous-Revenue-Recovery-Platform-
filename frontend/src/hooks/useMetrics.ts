import { useState, useEffect, useCallback } from 'react';
import { recoveryApi } from '../api/recovery';
import { RecoveryMetrics, ChartDataPoint, ActionPerformance } from '../types';

export const useMetrics = () => {
  const [metrics, setMetrics] = useState<RecoveryMetrics | null>(null);
  const [chartData, setChartData] = useState<ChartDataPoint[]>([]);
  const [actionPerformance, setActionPerformance] = useState<ActionPerformance[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAllMetrics = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [mRes, cRes, aRes] = await Promise.all([
        recoveryApi.getMetrics(),
        recoveryApi.getPerformanceChart(),
        recoveryApi.getActionPerformance(),
      ]);
      setMetrics(mRes);
      setChartData(cRes);
      setActionPerformance(aRes);
    } catch (err: any) {
      setError(err?.message || 'Failed to load recovery metrics.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAllMetrics();
  }, [fetchAllMetrics]);

  return { metrics, chartData, actionPerformance, loading, error, refetch: fetchAllMetrics };
};
