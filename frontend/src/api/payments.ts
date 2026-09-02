import { apiClient } from './client';
import { Customer, Payment } from '../types';

export const paymentsApi = {
  getCustomers: async (page = 1, pageSize = 20) => {
    const res = await apiClient.get('/api/customers', {
      params: { page, page_size: pageSize },
    });
    return res.data;
  },

  getCustomerById: async (customerId: string): Promise<Customer> => {
    const res = await apiClient.get(`/api/customers/${customerId}`);
    return res.data;
  },

  getPayments: async (params?: {
    status?: string;
    failure_reason?: string;
    page?: number;
    page_size?: number;
  }) => {
    const res = await apiClient.get('/api/payments', { params });
    return res.data;
  },

  getPaymentById: async (paymentId: string): Promise<Payment> => {
    const res = await apiClient.get(`/api/payments/${paymentId}`);
    return res.data;
  },
};
