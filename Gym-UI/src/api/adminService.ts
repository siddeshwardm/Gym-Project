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

export const adminService = {
  getDashboard: (): Promise<AdminDashboardResponse> =>
    apiClient.get('/dashboard/admin'),

  getAllUsers: async (role?: 'member' | 'trainer'): Promise<User[]> => {
    const response: any = await apiClient.get('/admin/users', { params: role ? { role } : {} });
    // Handle both { users: [...] } and direct array responses
    return Array.isArray(response) ? response : (response?.users || []);
  },

  createUser: (userData: CreateUserRequest): Promise<User> =>
    apiClient.post('/admin/users', userData),

  getUserProfile: (userId: string): Promise<UserProfileResponse> =>
    apiClient.get(`/admin/users/${userId}`),

  updateUser: (userId: string, userData: Partial<User>): Promise<User> =>
    apiClient.put(`/admin/users/${userId}`, userData),

  toggleUserActive: (userId: string): Promise<{ message: string; is_active: boolean }> =>
    apiClient.put(`/admin/users/${userId}/toggle-active`, {}),

  deleteUser: (userId: string): Promise<{ message: string }> =>
    apiClient.delete(`/admin/users/${userId}`),

  // Workout Library
  getCategories: (): Promise<Category[]> =>
    apiClient.get('/workout-library/categories'),

  createCategory: (categoryData: CreateCategoryRequest): Promise<Category> =>
    apiClient.post('/workout-library/category', categoryData),

  updateCategory: (categoryId: string, categoryData: CreateCategoryRequest): Promise<Category> =>
    apiClient.put(`/workout-library/category/${categoryId}`, categoryData),

  deleteCategory: (categoryId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/category/${categoryId}`),

  createSubtype: (categoryId: string, subtypeData: CreateSubtypeRequest): Promise<Subtype> =>
    apiClient.post(`/workout-library/category/${categoryId}/subtype`, subtypeData),

  deleteSubtype: (categoryId: string, subtypeId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/category/${categoryId}/subtype/${subtypeId}`),

  createExercise: (categoryId: string, subtypeId: string, exerciseData: CreateExerciseRequest): Promise<Exercise> =>
    apiClient.post(`/workout-library/exercise`, { ...exerciseData, category_id: categoryId, subtype_id: subtypeId }),

  deleteExercise: (exerciseId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/exercise/${exerciseId}`),

  // QR Code Management
  generateQR: (): Promise<any> =>
    apiClient.post('/qr-code/generate', {}),

  getCurrentQR: (): Promise<any> =>
    apiClient.get('/qr-code/current'),

  // Attendance Management
  getTodayAttendance: (): Promise<any> =>
    apiClient.get('/attendance/today'),

  getMemberAttendance: (memberId: string): Promise<any> =>
    apiClient.get(`/attendance/member/${memberId}`),

  // Admin Profile Management
  getMyProfile: (): Promise<UserProfileResponse> =>
    apiClient.get('/auth/me'),

  updateMyProfile: (profileData: Partial<UpdateAdminProfileRequest>): Promise<UserProfileResponse> =>
    apiClient.patch('/auth/me', profileData),

  changePassword: (passwordData: ChangePasswordRequest): Promise<{ message: string; user_id: string }> =>
    apiClient.patch('/auth/change-password', passwordData),
};
