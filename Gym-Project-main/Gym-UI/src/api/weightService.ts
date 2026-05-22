import apiClient from './client';

export interface DailyWeightStatus {
  date: string; // YYYY-MM-DD
  logged: boolean;
  weight?: number;
  unit?: 'kg' | 'lb';
}

export interface DailyWeightUpsertRequest {
  weight: number;
  unit?: 'kg' | 'lb';
}

export interface DailyWeightUpsertResponse {
  id: string;
  member_id: string;
  date: string;
  weight: number;
  unit: 'kg' | 'lb';
  created_at: string;
  updated_at: string;
}

export const weightService = {
  getDailyStatus: (): Promise<DailyWeightStatus> => apiClient.get('/weight/daily/status'),
  upsertDaily: (payload: DailyWeightUpsertRequest): Promise<DailyWeightUpsertResponse> =>
    apiClient.post('/weight/daily', payload),
};

