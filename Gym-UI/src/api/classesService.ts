import apiClient from './client';

export interface Class {
  class_id: string;
  name: string;
  description?: string;
  trainer_id: string;
  trainer_name?: string;
  capacity: number;
  booked_count: number;
  available_slots: number;
  scheduled_at: string;
  duration: number;
  status: string;
  created_at: string;
}

export interface ClassListResponse {
  classes: Class[];
  total: number;
}

export interface BookingResponse {
  booking_id: string;
  member_id: string;
  class_id: string;
  booking_status: 'confirmed' | 'cancelled' | 'waitlisted';
  booked_at: string;
  cancelled_at?: string;
}

export interface MyBookingsResponse {
  bookings: BookingResponse[];
  total: number;
}

export interface ClassCreateRequest {
  name: string;
  description?: string;
  capacity: number;
  scheduled_at: string;
  duration: number;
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
  createClass: (data: ClassCreateRequest): Promise<Class> =>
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
