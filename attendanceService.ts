import client from './client';

export interface AttendanceRecord {
  id: string;
  check_in_time: string;
  status: string;
}

export const attendanceService = {
  /**
   * Logs a manual check-in for the current user
   */
  checkIn: async () => {
    const response = await client.post('/attendance/check-in');
    return response.data;
  },

  /**
   * Retrieves the paginated attendance history
   */
  getHistory: async (limit = 10, offset = 0) => {
    const response = await client.get(`/attendance/history?limit=${limit}&offset=${offset}`);
    return response.data;
  },

  /**
   * Checks if the user has already checked in for today.
   * Expected response: { isCheckedIn: boolean, record?: AttendanceRecord }
   */
  getTodayStatus: async () => {
    const response = await client.get('/attendance/today-status');
    return response.data;
  }
};