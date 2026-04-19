import apiClient from './client';

export interface Report {
  _id: string;
  member_id?: string;
  report_type: string;
  file_url: string;
  generated_at: string;
  period_start: string;
  period_end: string;
}

export interface WorkoutReport {
  total_workouts: number;
  completed_workouts: number;
  average_duration: number;
  favorite_exercises: string[];
  progress_summary: string;
}

export interface FinancialReport {
  total_revenue: number;
  new_members: number;
  active_subscriptions: number;
  avg_subscription_value: number;
  churn_rate: number;
}

export interface AttendanceReport {
  total_members: number;
  average_attendance_rate: number;
  peak_hours: string[];
  member_attendance_details: Array<{
    member_id: string;
    member_name: string;
    attendance_rate: number;
    check_ins: number;
  }>;
}

export const reportsService = {
  // Export personal workout data
  exportWorkoutData: (format: 'csv' | 'pdf' = 'csv'): Promise<Blob> =>
    apiClient.get('/api/progress/export', { params: { format }, responseType: 'blob' }),

  // Get personal progress report
  getWorkoutReport: (startDate?: string, endDate?: string): Promise<WorkoutReport> =>
    apiClient.get('/api/progress/member-report', {
      params: { ...(startDate && { start_date: startDate }), ...(endDate && { end_date: endDate }) },
    }),

  // Admin: Financial reports
  getFinancialReport: (startDate: string, endDate: string): Promise<FinancialReport> =>
    apiClient.get('/api/admin/financial-reports', { params: { start_date: startDate, end_date: endDate } }),

  // Admin: Revenue report
  getRevenueReport: (period: 'daily' | 'weekly' | 'monthly' | 'yearly'): Promise<{ revenue: number[]; labels: string[] }> =>
    apiClient.get('/api/admin/revenue-report', { params: { period } }),

  // Admin: Attendance report
  getAttendanceReport: (startDate: string, endDate: string): Promise<AttendanceReport> =>
    apiClient.get('/api/admin/attendance-report', { params: { start_date: startDate, end_date: endDate } }),

  // Export attendance data
  exportAttendanceData: (startDate: string, endDate: string, format: 'csv' | 'pdf' = 'csv'): Promise<Blob> =>
    apiClient.get('/api/admin/attendance-export', {
      params: { start_date: startDate, end_date: endDate, format },
      responseType: 'blob',
    }),

  // Export member list
  exportMemberList: (role?: string, format: 'csv' | 'pdf' = 'csv'): Promise<Blob> =>
    apiClient.get('/api/admin/members-export', {
      params: { ...(role && { role }), format },
      responseType: 'blob',
    }),

  // Get report history
  getReportHistory: (page = 1, pageSize = 20): Promise<{ reports: Report[]; total: number }> =>
    apiClient.get('/api/reports/history', { params: { page, page_size: pageSize } }),
};
