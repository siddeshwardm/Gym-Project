import apiClient from './client';

export interface AvailabilitySlot {
  _id: string;
  trainer_id: string;
  day_of_week: number; // 0-6 (Sunday-Saturday)
  start_time: string; // HH:MM format
  end_time: string; // HH:MM format
  is_available: boolean;
  max_bookings?: number;
  current_bookings?: number;
}

export interface AvailabilityResponse {
  slots: AvailabilitySlot[];
  trainer_id: string;
  trainer_name: string;
}

export const availabilityService = {
  // Create trainer availability
  createAvailability: (data: Omit<AvailabilitySlot, '_id'>): Promise<AvailabilitySlot> =>
    apiClient.post('/api/availability', data),

  // Get trainer availability
  getTrainerAvailability: (trainerId: string): Promise<AvailabilityResponse> =>
    apiClient.get(`/api/availability/${trainerId}`),

  // Update availability slot
  updateAvailability: (slotId: string, data: Partial<AvailabilitySlot>): Promise<AvailabilitySlot> =>
    apiClient.put(`/api/availability/${slotId}`, data),

  // Delete availability slot
  deleteAvailability: (slotId: string): Promise<{ message: string }> =>
    apiClient.delete(`/api/availability/${slotId}`),

  // Get available trainers for a time slot
  getAvailableTrainers: (dayOfWeek: number, startTime: string, endTime: string): Promise<{ trainers: AvailabilityResponse[] }> =>
    apiClient.get('/api/availability/available-trainers', {
      params: { day_of_week: dayOfWeek, start_time: startTime, end_time: endTime },
    }),
};
