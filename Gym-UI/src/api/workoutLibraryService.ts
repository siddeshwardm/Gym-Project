import apiClient from './client';
import type { Category } from '@/types/gym';

export interface Exercise {
  _id: string;
  name: string;
  description: string;
  category_id: string;
  subtype_id: string;
  muscle_groups: string[];
  difficulty_level: string;
  equipment_required: string[];
  instructions: string[];
  image_url?: string;
  video_url?: string;
  is_active: boolean;
  created_at: string;
}

export interface Subtype {
  _id: string;
  name: string;
  category_id: string;
  description: string;
  is_active: boolean;
}

export interface CategoryResponse {
  _id: string;
  name: string;
  description: string;
  icon_url?: string;
  color?: string;
  is_active: boolean;
  created_at: string;
}

export interface CategoryListResponse {
  categories: CategoryResponse[];
  total: number;
}

export interface ExerciseListResponse {
  exercises: Exercise[];
  total: number;
  page: number;
  page_size: number;
}

export interface SearchExerciseResponse {
  exercises: Exercise[];
  total: number;
}

export const workoutLibraryService = {
  // Categories
  getCategories: async (): Promise<Category[]> => {
    const response = await apiClient.get('/workout-library/categories');
    return (response?.categories ?? response) as Category[];
  },

  getCategoryById: (categoryId: string): Promise<CategoryResponse> =>
    apiClient.get(`/workout-library/category/${categoryId}`),

  createCategory: (data: { name: string; description: string; icon_url?: string; color?: string }): Promise<CategoryResponse> =>
    apiClient.post('/workout-library/category', data),

  updateCategory: (categoryId: string, data: Partial<{ name: string; description: string; icon_url?: string; color?: string }>): Promise<CategoryResponse> =>
    apiClient.put(`/workout-library/category/${categoryId}`, data),

  deleteCategory: (categoryId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/category/${categoryId}`),

  // Subtypes
  getSubtypesByCategory: (categoryId: string): Promise<Subtype[]> =>
    apiClient.get(`/workout-library/category/${categoryId}/subtypes`),

  createSubtype: (categoryId: string, data: { name: string; description: string }): Promise<Subtype> =>
    apiClient.post(`/workout-library/category/${categoryId}/subtype`, data),

  updateSubtype: (categoryId: string, subtypeId: string, data: Partial<{ name: string; description: string }>): Promise<Subtype> =>
    apiClient.put(`/workout-library/category/${categoryId}/subtype/${subtypeId}`, data),

  deleteSubtype: (categoryId: string, subtypeId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/category/${categoryId}/subtype/${subtypeId}`),

  // Exercises
  getExercises: (categoryId?: string, subtypeId?: string, page = 1, pageSize = 20): Promise<ExerciseListResponse> =>
    apiClient.get('/workout-library/exercises', {
      params: {
        ...(categoryId && { category_id: categoryId }),
        ...(subtypeId && { subtype_id: subtypeId }),
        page,
        page_size: pageSize,
      },
    }),

  getExerciseById: (exerciseId: string): Promise<Exercise> =>
    apiClient.get(`/workout-library/exercise/${exerciseId}`),

  createExercise: (data: Partial<Exercise>): Promise<Exercise> =>
    apiClient.post('/workout-library/exercise', data),

  updateExercise: (exerciseId: string, data: Partial<Exercise>): Promise<Exercise> =>
    apiClient.put(`/workout-library/exercise/${exerciseId}`, data),

  deleteExercise: (exerciseId: string): Promise<{ message: string }> =>
    apiClient.delete(`/workout-library/exercise/${exerciseId}`),

  // Search
  searchExercises: (query: string, muscleGroup?: string, difficulty?: string): Promise<SearchExerciseResponse> =>
    apiClient.get('/workout-library/search', {
      params: {
        q: query,
        ...(muscleGroup && { muscle_group: muscleGroup }),
        ...(difficulty && { difficulty: difficulty }),
      },
    }),

  // Media upload
  uploadExerciseMedia: (exerciseId: string, file: File, mediaType: 'image' | 'video'): Promise<{ url: string; type: string }> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('media_type', mediaType);
    return apiClient.post(`/workout-library/exercise/${exerciseId}/upload-media`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};
