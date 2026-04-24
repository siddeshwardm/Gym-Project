import apiClient from './client';
import type { User, Category, Subtype, Exercise } from '@/types/gym';

export interface AdminDashboardResponse {
  total_members: number;
  total_trainers: number;
  today_attendance: number;
  active_memberships: number;
  recent_activities?: Array<{
    action: string;
    user: string;
    time: string;
  }>;
}

export interface CreateUserRequest {
  role: 'member' | 'trainer';
  name: string;
  email: string;
  phone_number?: string;
  password: string;
  assigned_trainer?: string;
}

export interface UserProfileResponse extends User {
  medical_profile?: {
    medical_conditions: string[];
    current_medications: string;
    allergies: string;
    injuries: string[];
  };
  physical_stats?: {
    height: number;
    weight: number;
    blood_group: string;
    date_of_birth: string;
    gender: string;
  };
  emergency_contact?: {
    full_name: string;
    phone_number: string;
    relationship: string;
  };
}

export interface CreateCategoryRequest {
  name: string;
  description?: string;
}

export interface CreateSubtypeRequest {
  name: string;
}

export interface CreateExerciseRequest {
  name: string;
  description?: string;
  default_sets: number;
  default_reps: number;
}

export interface UpdateAdminProfileRequest {
  name?: string;
  email?: string;
  phone_number?: string;
  bio?: string;
  address?: string;
}

export interface ChangePasswordRequest {
  current_password: string;
  new_password: string;
  confirm_password: string;
}

export interface UpdateMembershipRequest {
  tier: 'standard' | 'premium' | 'elite';
  duration: 'monthly' | 'yearly';
}

export interface MembershipStats {
  [key: string]: number;
}

export interface FinancialReports {
  monthly_recurring_revenue: number;
  churn_rate: string;
  peak_attendance: Array<{ hour: string; count: number }>;
}

export const adminService = {
  // ===== DASHBOARD =====
  getDashboard: (): Promise<AdminDashboardResponse> =>
    apiClient.get('/dashboard/admin'),

  // ===== USER MANAGEMENT =====
  getAllUsers: async (role?: 'member' | 'trainer'): Promise<User[]> => {
    const response: any = await apiClient.get('/dashboard/admin/users', { params: role ? { role } : {} });
    return Array.isArray(response) ? response : (response?.users || []);
  },

  createUser: (userData: CreateUserRequest): Promise<User> =>
    apiClient.post('/dashboard/admin/users', userData),

  getUserProfile: (userId: string): Promise<UserProfileResponse> =>
    apiClient.get(`/dashboard/admin/users/${userId}`),

  updateUser: (userId: string, userData: Partial<User>): Promise<User> =>
    apiClient.put(`/dashboard/admin/users/${userId}`, userData),

  toggleUserActive: (userId: string): Promise<{ message: string; is_active: boolean }> =>
    apiClient.put(`/dashboard/admin/users/${userId}/toggle-active`, {}),

  deleteUser: (userId: string): Promise<{ message: string }> =>
    apiClient.delete(`/dashboard/admin/users/${userId}`),

  // ===== MEMBERSHIP MANAGEMENT =====
  updateMemberMembership: (memberId: string, membershipData: UpdateMembershipRequest): Promise<any> =>
    apiClient.put(`/membership/${memberId}`, membershipData),

  notifyExpiringMemberships: (daysAhead: number = 7): Promise<{ message: string; notifications_created: number; messages_sent: number }> =>
    apiClient.post('/membership/notify-expiring-memberships', { days_ahead: daysAhead }),

  // ===== WORKOUT LIBRARY =====
  getCategories: (): Promise<Category[]> =>
    apiClient.get('/workout-library/categories').then(res => res.categories || []),

  createCategory: (categoryData: CreateCategoryRequest): Promise<Category> =>
    apiClient.post('/workout-library/category', categoryData),

  updateCategory: (categoryId: string, categoryData: CreateCategoryRequest): Promise<Category> =>
    apiClient.put(`/workout-library/category/${categoryId}`, categoryData),

  deleteCategory: (categoryId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/category/${categoryId}`),

  createSubtype: (categoryId: string, subtypeData: CreateSubtypeRequest): Promise<Subtype> =>
    apiClient.post(`/workout-library/category/${categoryId}/subtype`, subtypeData),

  updateSubtype: (categoryId: string, subtypeId: string, subtypeData: CreateSubtypeRequest): Promise<Subtype> =>
    apiClient.put(`/workout-library/category/${categoryId}/subtype/${subtypeId}`, subtypeData),

  deleteSubtype: (categoryId: string, subtypeId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/category/${categoryId}/subtype/${subtypeId}`),

  createExercise: (categoryId: string, subtypeId: string, exerciseData: CreateExerciseRequest): Promise<Exercise> =>
    apiClient.post(`/workout-library/category/${categoryId}/subtype/${subtypeId}/exercise`, exerciseData),

  updateExercise: (categoryId: string, subtypeId: string, exerciseId: string, exerciseData: Partial<CreateExerciseRequest>): Promise<Exercise> =>
    apiClient.put(`/workout-library/category/${categoryId}/subtype/${subtypeId}/exercise/${exerciseId}`, exerciseData),

  updateExerciseMedia: (categoryId: string, subtypeId: string, exerciseId: string, mediaData: any): Promise<Exercise> =>
    apiClient.put(`/workout-library/category/${categoryId}/subtype/${subtypeId}/exercise/${exerciseId}/media`, mediaData),

  deleteExercise: (categoryId: string, subtypeId: string, exerciseId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/category/${categoryId}/subtype/${subtypeId}/exercise/${exerciseId}`),

  // ===== QR CODE MANAGEMENT =====
  generateQR: (): Promise<any> =>
    apiClient.post('/qr-code/generate', {}),

  getCurrentQR: (): Promise<any> =>
    apiClient.get('/qr-code/current'),

  // ===== ATTENDANCE MANAGEMENT =====
  getTodayAttendance: (): Promise<any> =>
    apiClient.get('/attendance/today'),

  getMemberAttendance: (memberId: string): Promise<any> =>
    apiClient.get(`/attendance/member/${memberId}`),

  // ===== REPORTS & ANALYTICS =====
  getFinancialReports: (): Promise<FinancialReports> =>
    apiClient.get('/api/admin/financial-reports'),

  getRevenueReport: (format: 'csv' | 'pdf' = 'csv', startDate?: string, endDate?: string): Promise<Blob> =>
    apiClient.get('/api/admin/revenue-report', {
      params: { format, ...(startDate && { start_date: startDate }), ...(endDate && { end_date: endDate }) },
      responseType: 'blob',
    }),

  getAttendanceReport: (format: 'csv' | 'pdf' = 'csv', startDate?: string, endDate?: string): Promise<Blob> =>
    apiClient.get('/api/admin/attendance-report', {
      params: { format, ...(startDate && { start_date: startDate }), ...(endDate && { end_date: endDate }) },
      responseType: 'blob',
    }),

  // ===== NOTIFICATIONS =====
  sendBroadcastNotification: (title: string, message: string, type: string, targetRole?: string): Promise<{ message: string; sent_to: number }> =>
    apiClient.post('/api/notifications/broadcast', { title, message, type, target_role: targetRole }),

  // ===== SOCIAL FEEDS =====
  approveFeed: (feedId: string): Promise<{ message: string }> =>
    apiClient.post(`/social/feed/${feedId}/approve`, {}),

  rejectFeed: (feedId: string): Promise<{ message: string }> =>
    apiClient.post(`/social/feed/${feedId}/reject`, {}),

  // ===== ADMIN PROFILE MANAGEMENT =====
  getMyProfile: (): Promise<UserProfileResponse> =>
    apiClient.get('/auth/me'),

  updateMyProfile: (profileData: Partial<UpdateAdminProfileRequest>): Promise<UserProfileResponse> =>
    apiClient.patch('/auth/me', profileData),

  changePassword: (passwordData: ChangePasswordRequest): Promise<{ message: string; user_id: string }> =>
    apiClient.patch('/auth/change-password', passwordData),
};
