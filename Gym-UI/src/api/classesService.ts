import apiClient from './client';

export interface Class {
  _id: string;
  name: string;
  description: string;
  trainer_id: string;
  trainer_name: string;
  start_time: string;
  end_time: string;
  day_of_week: string;
  capacity: number;
  current_participants: number;
  location?: string;
  is_active: boolean;
  created_at: string;
}

export interface ClassListResponse {
  classes: Class[];
  total: number;
}

export interface BookingResponse {
  _id: string;
  member_id: string;
  class_id: string;
  class_name: string;
  booking_date: string;
  status: 'confirmed' | 'cancelled' | 'completed';
  created_at: string;
}

export interface MyBookingsResponse {
  bookings: BookingResponse[];
  total: number;
}

export const classesService = {
  // Get all classes
  getClasses: (page = 1, pageSize = 20, trainerFilter?: string): Promise<ClassListResponse> =>
    apiClient.get('/api/classes', {
      params: {
        page,
        page_size: pageSize,
        ...(trainerFilter && { trainer_id: trainerFilter }),
      },
    }),

  // Get class details
  getClassById: (classId: string): Promise<Class> =>
    apiClient.get(`/api/classes/${classId}`),

  // Create class (trainer/admin only)
  createClass: (data: Partial<Class>): Promise<Class> =>
    apiClient.post('/api/classes', data),

  // Update class
  updateClass: (classId: string, data: Partial<Class>): Promise<Class> =>
    apiClient.put(`/api/classes/${classId}`, data),

  // Delete class
  deleteClass: (classId: string): Promise<{ message: string }> =>
    apiClient.delete(`/api/classes/${classId}`),

  // Book a class
  bookClass: (classId: string): Promise<BookingResponse> =>
    apiClient.post(`/api/bookings`, { class_id: classId }),

  // Get my bookings
  getMyBookings: (status?: string): Promise<MyBookingsResponse> =>
    apiClient.get('/api/bookings/my', { params: status ? { status } : {} }),

  // Cancel booking
  cancelBooking: (bookingId: string): Promise<{ message: string }> =>
    apiClient.delete(`/api/bookings/${bookingId}`),

  // Get attendees for a class
  getClassAttendees: (classId: string): Promise<{ attendees: number; total: number }> =>
    apiClient.get(`/api/classes/${classId}/attendees`),
};
