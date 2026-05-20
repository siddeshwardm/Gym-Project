import apiClient from './client';
import type { MemberWorkout, MemberStats, Category, MembershipPlan, User } from '@/types/gym';

// ===== MEMBERSHIP INTERFACES =====

export interface MembershipPricingRequest {
  tier: 'standard' | 'premium' | 'elite';
  duration: 'monthly' | 'yearly';
}

export interface MembershipPricingResponse {
  tier: string;
  duration: string;
  months: number;
  base_monthly_price: number;
  base_amount: number;
  discount_percentage: number;
  discount_amount: number;
  final_amount: number;
  valid_until: string;
  breakdown: Record<string, any>;
  features: Record<string, any>;
}

export interface AllMembershipPricingResponse {
  [key: string]: MembershipPricingResponse[];
}

export interface MembershipComparisonResponse {
  tier: string;
  monthly_option: Record<string, any>;
  yearly_option: Record<string, any>;
  savings: Record<string, any>;
}

export interface MembershipPurchaseRequest {
  tier: 'standard' | 'premium' | 'elite';
  duration: 'monthly' | 'yearly';
}

export interface MembershipPurchaseResponse {
  message: string;
  membership_plan: {
    tier: string;
    duration: string;
    amount: number;
    valid_till: string;
    is_active: boolean;
    features: Record<string, any>;
    purchased_at: string;
  };
  pricing_breakdown: Record<string, any>;
}

export interface MembershipUpdateRequest {
  member_id: string;
  tier: 'standard' | 'premium' | 'elite';
  duration: 'monthly' | 'yearly';
}

export interface MemberMembershipResponse {
  member_id: string;
  membership_plan: {
    tier: string;
    duration: string;
    amount: number;
    valid_till: string;
    is_active: boolean;
    features: Record<string, any>;
    purchased_at?: string;
    updated_at?: string;
    updated_by?: string;
  } | null;
  status: string;
  is_active: boolean;
}

// Same payload shape as `GET /membership/member/{member_id}` but used for the logged-in member.
export type MyMembershipResponse = MemberMembershipResponse;

export interface NotifyExpiringMembershipsResponse {
  message: string;
}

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

export interface TodayWorkoutResponse {
  date: string;
  member_id: string;
  member_name: string;
  workouts: MemberWorkout[];
  has_workouts: boolean;
  suggestion?: string;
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

  getTodayWorkout: (): Promise<TodayWorkoutResponse> =>
    apiClient.get('/member-workouts/today'),

  getMyWorkouts: (status?: string): Promise<WorkoutListResponse> =>
    apiClient.get('/member-workouts/my-workouts', { params: status ? { status } : {} }),

  getWorkoutDetails: (workoutId: string): Promise<MemberWorkout> =>
    apiClient.get(`/member-workouts/${workoutId}`),

  logExerciseSet: (workoutId: string, exerciseId: string, setData: LogSetRequest): Promise<any> =>
    apiClient.post(`/member-workouts/${workoutId}/exercise/${exerciseId}/log-set`, setData),

  updateExerciseStatus: (workoutId: string, exerciseId: string, data: Partial<{ is_completed?: boolean; status?: string; notes?: string }>): Promise<any> =>
    apiClient.put(`/member-workouts/${workoutId}/exercise/${exerciseId}`, data),

  completeWorkout: (workoutId: string, feedback?: CompleteWorkoutRequest): Promise<any> =>
    apiClient.put(`/member-workouts/${workoutId}/complete`, feedback || {}),

  checkIn: (): Promise<CheckInResponse> =>
    apiClient.post('/attendance/check-in'),

  getAttendance: (limit = 30): Promise<AttendanceResponse> =>
    apiClient.get('/attendance/my-attendance', { params: { limit } }),

  getMembership: (): Promise<MyMembershipResponse> =>
    apiClient.get('/membership/member/me'),

  getWorkoutLibrary: async (): Promise<Category[]> => {
    const response = await apiClient.get('/workout-library/categories');
    return (response?.categories ?? response) as Category[];
  },

  selfAssignWorkout: (workoutData: SelfAssignRequest): Promise<any> =>
    apiClient.post('/member-workouts/self-assign', workoutData),

  // ===== MEMBERSHIP API METHODS =====

  /**
   * Get membership pricing for a specific tier and duration
   * GET /membership/pricing
   */
  getMembershipPricing: (tier: string, duration: string): Promise<MembershipPricingResponse> =>
    apiClient.get('/membership/pricing', { params: { tier, duration } }),

  /**
   * Get all available membership pricing options
   * GET /membership/pricing/all
   */
  getAllMembershipPricing: (): Promise<AllMembershipPricingResponse> =>
    apiClient.get('/membership/pricing/all'),

  /**
   * Compare monthly vs yearly pricing for a specific tier
   * GET /membership/pricing/compare/{tier}
   */
  compareMembershipPricing: (tier: string): Promise<MembershipComparisonResponse> =>
    apiClient.get(`/membership/pricing/compare/${tier}`),

  /**
   * Purchase a membership plan
   * POST /membership/purchase
   */
  purchaseMembership: (purchaseData: MembershipPurchaseRequest): Promise<MembershipPurchaseResponse> =>
    apiClient.post('/membership/purchase', purchaseData),

  /**
   * Get a specific member's membership details (Admin/Trainer endpoint)
   * GET /membership/member/{member_id}
   */
  getMemberMembership: (memberId: string): Promise<MemberMembershipResponse> =>
    apiClient.get(`/membership/member/${memberId}`),

  /**
   * Update a member's membership (Admin endpoint)
   * PUT /membership/{member_id}
   */
  updateMemberMembership: (memberId: string, updateData: Omit<MembershipUpdateRequest, 'member_id'>): Promise<any> =>
    apiClient.put(`/membership/${memberId}`, {
      tier: updateData.tier,
      duration: updateData.duration,
    }),

  /**
   * Notify members whose memberships are expiring soon (Admin endpoint)
   * POST /membership/notify-expiring-memberships
   */
  notifyExpiringMemberships: (daysAhead?: number): Promise<NotifyExpiringMembershipsResponse> =>
    apiClient.post('/membership/notify-expiring-memberships', {}, { params: { days_ahead: daysAhead || 7 } }),
};
