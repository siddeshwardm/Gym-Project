import apiClient from './client';

export interface Message {
  _id: string;
  sender_id: string;
  recipient_id: string;
  content: string;
  attachment_url?: string;
  is_read: boolean;
  sent_at: string;
  read_at?: string;
}

export interface Conversation {
  participant_id: string;
  participant_name: string;
  last_message: string;
  last_message_time: string;
  unread_count: number;
}

export interface MessageListResponse {
  messages: Message[];
  total: number;
  page: number;
}

export interface ConversationListResponse {
  conversations: Conversation[];
  total: number;
}

export const messagesService = {
  // Get conversations
  getConversations: (page = 1, pageSize = 20): Promise<ConversationListResponse> =>
    apiClient.get('/api/messages/conversations', { params: { page, page_size: pageSize } }),

  // Get messages with a user
  getMessages: (userId: string, page = 1, pageSize = 50): Promise<MessageListResponse> =>
    apiClient.get(`/api/messages/${userId}`, { params: { page, page_size: pageSize } }),

  // Send message
  sendMessage: (recipientId: string, content: string, attachmentUrl?: string): Promise<Message> =>
    apiClient.post('/api/messages/send', {
      recipient_id: recipientId,
      content,
      ...(attachmentUrl && { attachment_url: attachmentUrl }),
    }),

  // Mark message as read
  markAsRead: (messageId: string): Promise<{ message: string }> =>
    apiClient.patch(`/api/messages/${messageId}/read`, {}),

  // Delete message
  deleteMessage: (messageId: string): Promise<{ message: string }> =>
    apiClient.delete(`/api/messages/${messageId}`),

  // Search messages
  searchMessages: (query: string, recipientId?: string): Promise<MessageListResponse> =>
    apiClient.get('/api/messages/search', {
      params: {
        q: query,
        ...(recipientId && { recipient_id: recipientId }),
      },
    }),

  // Send bulk message (admin/trainer only)
  sendBulkMessage: (recipientIds: string[], content: string): Promise<{ message: string; sent_count: number }> =>
    apiClient.post('/api/messages/bulk-send', {
      recipient_ids: recipientIds,
      content,
    }),
};
