import apiClient from './client';
import type { MemberWorkout, MemberStats, Category, MembershipPlan, User } from '@/types/gym';

export interface MemberDashboardResponse {
  member_name: string;
  total_workouts: number;
  completed_workouts: number;
  pending_workouts: number;
  current_streak: number;
  total_attendance: number;
  membership_status: string;
  membership_valid_till: string;
  assigned_trainer: {
    id: string;
    name: string;
  } | null;
}

export interface MemberProfileResponse extends User {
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

export interface WorkoutListResponse {
  workouts: MemberWorkout[];
  total: number;
}

export interface AttendanceResponse {
  attendance: Array<{
    attendance_id: string;
    timestamp: string;
  }>;
  total: number;
  current_month: number;
}

export interface CheckInResponse {
  message: string;
  timestamp: string;
  streak: number;
}

export interface LogSetRequest {
  actual_reps: number[];
  actual_weight: number;
}

export interface CompleteWorkoutRequest {
  member_feedback?: string;
}

export interface SelfAssignRequest {
  category_id: string;
  subtype_id: string;
  target_date: string;
}

export const memberService = {
  getDashboard: (memberId?: string): Promise<MemberDashboardResponse> => {
    const id = memberId || localStorage.getItem('user_id') || 'me';
    return apiClient.get(`/dashboard/member/${id}`);
  },

  getProfile: (): Promise<MemberProfileResponse> =>
    apiClient.get('/auth/me'),

  updateProfile: (profileData: Partial<MemberProfileResponse>): Promise<MemberProfileResponse> =>
    apiClient.patch('/auth/me', profileData),

  getTodayWorkout: (): Promise<MemberWorkout> =>
    apiClient.get('/member-workouts/today'),

  getMyWorkouts: (status?: string): Promise<WorkoutListResponse> =>
    apiClient.get('/member-workouts/my-workouts', { params: status ? { status } : {} }),

  getWorkoutDetails: (workoutId: string): Promise<MemberWorkout> =>
    apiClient.get(`/member-workouts/${workoutId}`),

  logExerciseSet: (workoutId: string, exerciseId: string, setData: LogSetRequest): Promise<any> =>
    apiClient.post(`/member-workouts/${workoutId}/exercise/${exerciseId}/log-set`, setData),

  completeWorkout: (workoutId: string, feedback?: CompleteWorkoutRequest): Promise<any> =>
    apiClient.put(`/member-workouts/${workoutId}/complete`, feedback || {}),

  checkIn: (): Promise<CheckInResponse> =>
    apiClient.post('/attendance/check-in'),

  getAttendance: (limit = 30): Promise<AttendanceResponse> =>
    apiClient.get('/attendance/my-attendance', { params: { limit } }),

  getMembership: (): Promise<{ current_membership: MembershipPlan; days_remaining: number }> =>
    apiClient.get('/membership/member/me'),

  getWorkoutLibrary: (): Promise<Category[]> =>
    apiClient.get('/workout-library/categories'),

  selfAssignWorkout: (workoutData: SelfAssignRequest): Promise<any> =>
    apiClient.post('/member-workouts/self-assign-workout', workoutData),
};
