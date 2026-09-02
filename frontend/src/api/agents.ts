import { apiClient } from './client';
import { AgentStatus, AgentActivity } from '../types';

export const agentsApi = {
  getStatus: async (): Promise<AgentStatus> => {
    const res = await apiClient.get('/api/agent/status');
    return res.data;
  },

  getActivity: async (limit = 50): Promise<AgentActivity[]> => {
    const res = await apiClient.get('/api/agent/activity', {
      params: { limit },
    });
    return res.data;
  },
};
