import apiClient from './client';

export interface Payment {
  _id: string;
  member_id: string;
  amount: number;
  currency: string;
  payment_method: string;
  status: 'pending' | 'completed' | 'failed' | 'refunded';
  subscription_id?: string;
  transaction_id: string;
  description: string;
  paid_at?: string;
  created_at: string;
}

export interface Subscription {
  _id: string;
  member_id: string;
  plan_id: string;
  plan_name: string;
  status: 'active' | 'paused' | 'cancelled';
  start_date: string;
  renewal_date: string;
  auto_renew: boolean;
  created_at: string;
}

export interface BillingHistoryResponse {
  payments: Payment[];
  total: number;
  page: number;
}

export interface SubscriptionResponse {
  subscriptions: Subscription[];
  total: number;
}

export const paymentService = {
  // Get billing history
  getBillingHistory: (page = 1, pageSize = 20): Promise<BillingHistoryResponse> =>
    apiClient.get('/membership/billing-history', { params: { page, page_size: pageSize } }),

  // Get subscriptions
  getSubscriptions: (): Promise<SubscriptionResponse> =>
    apiClient.get('/membership/subscriptions'),

  // Get payment details
  getPaymentDetails: (paymentId: string): Promise<Payment> =>
    apiClient.get(`/api/payments/${paymentId}`),

  // Process payment
  processPayment: (data: {
    amount: number;
    payment_method: string;
    plan_id?: string;
    description: string;
  }): Promise<{ payment_id: string; status: string; redirect_url?: string }> =>
    apiClient.post('/api/payments/process', data),

  // Update subscription
  updateSubscription: (subscriptionId: string, data: Partial<Subscription>): Promise<Subscription> =>
    apiClient.put(`/api/payments/subscription/${subscriptionId}`, data),

  // Cancel subscription
  cancelSubscription: (subscriptionId: string): Promise<{ message: string }> =>
    apiClient.post(`/api/payments/subscription/${subscriptionId}/cancel`, {}),

  // Webhook endpoint for payment provider (Stripe, Razorpay, etc)
  handlePaymentWebhook: (data: any): Promise<{ status: string }> =>
    apiClient.post('/api/payments/webhook', data),
};
