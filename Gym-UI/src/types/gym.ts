// User types
export type UserRole = 'admin' | 'trainer' | 'member';

export interface User {
  id: string;
  role: UserRole;
  name: string;
  email: string;
  phone_number?: string;
  avatar?: string;
  membership_plan?: MembershipPlan;
  assigned_trainer?: Trainer;
  is_active: boolean;
  created_at: string;
}

export interface Trainer {
  id: string;
  name: string;
  email: string;
  phone_number?: string;
  avatar?: string;
}

export interface MembershipPlan {
  tier: 'bronze' | 'silver' | 'gold' | 'platinum';
  start_date: string;
  end_date: string;
  days_remaining: number;
}

// Workout types
export interface Category {
  id: string;
  name: string;
  description?: string;
  image?: string;
  subtypes: Subtype[];
}

export interface Subtype {
  id: string;
  name: string;
  exercises: Exercise[];
}

export interface Exercise {
  id: string;
  name: string;
  description?: string;
  default_sets: number;
  default_reps: number;
  muscle_groups?: string[];
  equipment?: string[];
  media_url?: string;
  thumbnail_url?: string;
}

export interface MemberWorkout {
  workout_id: string;
  member_id: string;
  category?: string;
  subtype?: string;
  category_name?: string;
  subtype_name?: string;
  status: 'assigned' | 'in_progress' | 'completed';
  target_date: string;
  assigned_date: string;
  completion_date?: string;
  exercises: AssignedExercise[];
  trainer_notes?: string;
  member_feedback?: string;
}

export interface AssignedExercise {
  exercise_id: string;
  exercise_name: string;
  default_sets: number;
  default_reps: number;
  completed_sets: CompletedSet[];
  is_completed: boolean;
  status?: 'not_started' | 'in_progress' | 'completed';
  notes?: string;
}

export interface CompletedSet {
  set_number: number;
  actual_reps: number;
  actual_weight?: number;
  completed_at: string;
}

// Dashboard stats
export interface AdminStats {
  total_members: number;
  total_trainers: number;
  today_attendance: number;
  active_memberships: number;
  member_growth: number[];
}

export interface TrainerStats {
  assigned_members: number;
  total_workouts: number;
  pending_workouts: number;
  completion_rate: number;
}

export interface MemberStats {
  total_workouts: number;
  completed_this_week: number;
  current_streak: number;
  attendance_this_month: number;
}
