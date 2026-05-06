import apiClient from './client';
import type { User, Category, MemberWorkout } from '@/types/gym';

export interface TrainerDashboardResponse {
  trainer_name: string;
  total_assigned_members: number;
  total_assigned_workouts: number;
  pending_workouts: number;
  completed_workouts: number;
  today_scheduled_workouts: number;
  completion_rate: number;
}

export interface TrainerMember {
  id: string;
  name: string;
  email: string;
  phone_number?: string;
  last_attendance?: string;
  total_workouts: number;
  completed_workouts: number;
  is_active: boolean;
}

export interface TrainerMembersResponse {
  members: TrainerMember[];
  total: number;
}

export interface MemberDetailsResponse {
  member: User;
  recent_attendance: Array<{ timestamp: string }>;
  recent_workouts: MemberWorkout[];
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

export interface AssignWorkoutRequest {
  member_id: string;
  category_id: string;
  subtype_id: string;
  target_date: string;
  trainer_notes?: string;
}

export interface AssignWorkoutResponse {
  workout_id: string;
  member_id: string;
  member_name?: string;
  assigned_by: string;
  assigned_by_name?: string;
  assignment_type: string;
  assigned_date: string;
  target_date: string;
  category_id: string;
  category_name: string;
  subtype_id: string;
  subtype_name: string;
  exercises: any[];
  status: string;
  completion_date?: string;
  trainer_notes?: string;
  member_feedback?: string;
}

export interface MemberProgressResponse {
  member: {
    id: string;
    name: string;
    email: string;
  };
  statistics: {
    total_workouts: number;
    completed: number;
    in_progress: number;
    pending: number;
    completion_rate: number;
  };
  workouts: MemberWorkout[];
}

export interface TrainerAssignmentsResponse {
  assignments: Array<{
    workout_id: string;
    member_id: string;
    member_name: string;
    category: string;
    subtype: string;
    status: string;
    target_date: string;
    exercise_count: number;
    completed_exercises: number;
  }>;
  total: number;
}

export const trainerService = {
  getDashboard: (): Promise<TrainerDashboardResponse> =>
    apiClient.get('/dashboard/trainer/me'),

  getMyMembers: (): Promise<TrainerMembersResponse> =>
    apiClient.get('/member-workouts/trainer/my-members'),

  addMember: (memberEmail: string): Promise<{ message: string; member: TrainerMember }> =>
    apiClient.post('/member-workouts/trainer/add-member', {}, { params: { member_email: memberEmail } }),

  getMemberDetails: (memberId: string): Promise<MemberDetailsResponse> =>
    apiClient.get(`/member-workouts/trainer/member/${memberId}`),

  getMemberProfile: (memberId: string): Promise<MemberProfileResponse> =>
    apiClient.get(`/member-workouts/trainer/member/${memberId}/profile`),

  getWorkoutLibrary: async (): Promise<Category[]> => {
    const response = await apiClient.get('/workout-library/categories');
    return (response?.categories ?? response) as Category[];
  },

  assignWorkout: (workoutData: AssignWorkoutRequest): Promise<AssignWorkoutResponse> =>
    apiClient.post('/member-workouts/assign', workoutData),

  getMyAssignments: (params?: { status?: string; member_id?: string }): Promise<TrainerAssignmentsResponse> =>
    apiClient.get('/member-workouts/trainer/assignments', { params }),

  getMemberProgress: (memberId: string, params?: { status?: string }): Promise<MemberProgressResponse> =>
    apiClient.get(`/member-workouts/trainer/member/${memberId}/workouts`, { params }),

  getMyProfile: (): Promise<MemberProfileResponse> =>
    apiClient.get('/auth/trainer/me'),

  updateMyProfile: (profileData: Partial<MemberProfileResponse>): Promise<MemberProfileResponse> =>
    apiClient.patch('/auth/trainer/me', profileData),
};
