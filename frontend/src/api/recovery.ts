import { apiClient } from './client';
import {
  RecoveryMetrics,
  RecoveryCaseDetails,
  CaseRunResponse,
  BatchRunResponse,
  TimelineEvent,
  AuditLogItem,
  ChartDataPoint,
  ActionPerformance,
} from '../types';

export interface OpportunityQueryParams {
  risk_level?: string;
  status?: string;
  min_amount?: number;
  max_amount?: number;
  limit?: number;
  offset?: number;
}

export const recoveryApi = {
  getOpportunities: async (params?: OpportunityQueryParams) => {
    const res = await apiClient.get('/api/recovery/opportunities', { params });
    return res.data;
  },

  getCaseDetails: async (caseId: string): Promise<RecoveryCaseDetails> => {
    const res = await apiClient.get(`/api/recovery/opportunities/${caseId}`);
    return res.data;
  },

  getMetrics: async (): Promise<RecoveryMetrics> => {
    const res = await apiClient.get('/api/recovery/metrics');
    return res.data;
  },

  getPerformanceChart: async (): Promise<ChartDataPoint[]> => {
    const res = await apiClient.get('/api/recovery/performance-chart');
    return res.data;
  },

  getActionPerformance: async (): Promise<ActionPerformance[]> => {
    const res = await apiClient.get('/api/recovery/action-performance');
    return res.data;
  },

  runCase: async (caseId: string): Promise<CaseRunResponse> => {
    const res = await apiClient.post(`/api/recovery/cases/${caseId}/run`);
    return res.data;
  },

  runNextAction: async (caseId: string): Promise<CaseRunResponse> => {
    const res = await apiClient.post(`/api/recovery/cases/${caseId}/next-action`);
    return res.data;
  },

  escalateCase: async (caseId: string, reason?: string) => {
    const res = await apiClient.post(`/api/recovery/cases/${caseId}/escalate`, { reason });
    return res.data;
  },

  stopCase: async (caseId: string) => {
    const res = await apiClient.post(`/api/recovery/cases/${caseId}/stop`);
    return res.data;
  },

  getCaseAuditTrail: async (caseId: string): Promise<AuditLogItem[]> => {
    const res = await apiClient.get(`/api/recovery/cases/${caseId}/audit`);
    return res.data;
  },

  getCaseTimeline: async (caseId: string): Promise<TimelineEvent[]> => {
    const res = await apiClient.get(`/api/recovery/cases/${caseId}/timeline`);
    return res.data;
  },

  runBatch: async (limit = 100): Promise<BatchRunResponse> => {
    const res = await apiClient.post('/api/recovery/run-batch', { limit });
    return res.data;
  },

  analyzePayments: async () => {
    const res = await apiClient.post('/api/recovery/analyze');
    return res.data;
  },

  resetDemoState: async () => {
    const res = await apiClient.post('/api/demo/reset');
    return res.data;
  },
};
