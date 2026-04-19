import apiClient from './client';

export interface Notification {
  _id: string;
  member_id: string;
  title: string;
  message: string;
  type: string;
  is_read: boolean;
  action_url?: string;
  created_at: string;
}

export interface NotificationListResponse {
  notifications: Notification[];
  unread_count: number;
  total: number;
}

export interface BroadcastData {
  title: string;
  message: string;
  type: string;
  target_role?: string;
}

export const notificationsService = {
  // Get user notifications
  getNotifications: (limit = 20, offset = 0): Promise<NotificationListResponse> =>
    apiClient.get('/api/notifications', { params: { limit, offset } }),

  // Mark notification as read
  markAsRead: (notificationId: string): Promise<{ message: string }> =>
    apiClient.patch(`/api/notifications/${notificationId}/read`, {}),

  // Mark all as read
  markAllAsRead: (): Promise<{ message: string }> =>
    apiClient.patch('/api/notifications/mark-all-read', {}),

  // Delete notification
  deleteNotification: (notificationId: string): Promise<{ message: string }> =>
    apiClient.delete(`/api/notifications/${notificationId}`),

  // Get unread count
  getUnreadCount: (): Promise<{ unread_count: number }> =>
    apiClient.get('/api/notifications/unread-count'),

  // Send broadcast notification (admin only)
  sendBroadcast: (data: BroadcastData): Promise<{ message: string; sent_to: number }> =>
    apiClient.post('/api/notifications/broadcast', data),

  // Send notification to specific members (admin only)
  sendToMembers: (memberIds: string[], data: BroadcastData): Promise<{ message: string }> =>
    apiClient.post('/api/notifications/send-to-members', { member_ids: memberIds, ...data }),
};
