import { apiClient } from './client';
import { ModelInfo, FeatureImportance } from '../types';

export const mlApi = {
  getModelInfo: async (): Promise<ModelInfo> => {
    const res = await apiClient.get('/api/ml/model-info');
    return res.data;
  },

  getFeatureImportance: async (): Promise<FeatureImportance> => {
    const res = await apiClient.get('/api/ml/feature-importance');
    return res.data;
  },
};
