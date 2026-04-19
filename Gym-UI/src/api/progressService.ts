import apiClient from './client';

export interface ProgressEntry {
  _id: string;
  member_id: string;
  exercise_id: string;
  routine_id?: string;
  reps: number;
  weight: number;
  duration?: number;
  notes?: string;
  logged_date: string;
  created_at: string;
}

export interface ProgressListResponse {
  progress: ProgressEntry[];
  total: number;
}

export interface ExerciseProgressResponse extends ProgressEntry {
  exercise_name: string;
  muscle_groups: string[];
}

export const progressService = {
  // Log exercise progress
  logProgress: (data: {
    exercise_id: string;
    routine_id?: string;
    reps: number;
    weight: number;
    duration?: number;
    notes?: string;
  }): Promise<ExerciseProgressResponse> =>
    apiClient.post('/progress/log', data),

  // Get member progress
  getMemberProgress: (memberId: string, page = 1, limit = 50): Promise<ProgressListResponse> =>
    apiClient.get(`/progress/member/${memberId}`, { params: { page, limit } }),

  // Get progress for specific routine
  getRoutineProgress: (routineId: string, page = 1, limit = 50): Promise<ProgressListResponse> =>
    apiClient.get(`/progress/routine/${routineId}`, { params: { page, limit } }),

  // Get progress for specific exercise
  getExerciseProgress: (exerciseId: string, page = 1, limit = 50): Promise<ProgressListResponse> =>
    apiClient.get(`/progress/exercise/${exerciseId}`, { params: { page, limit } }),

  // Update progress entry
  updateProgress: (progressId: string, data: Partial<ProgressEntry>): Promise<ExerciseProgressResponse> =>
    apiClient.put(`/progress/${progressId}`, data),

  // Delete progress entry
  deleteProgress: (progressId: string): Promise<{ message: string }> =>
    apiClient.delete(`/progress/${progressId}`),
};
