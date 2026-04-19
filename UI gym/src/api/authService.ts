import apiClient from './client';
import type { User } from '@/types/gym';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  name: string;
  email: string;
  phone_number?: string;
  password: string;
  role?: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export const authService = {
  login: (credentials: LoginRequest): Promise<LoginResponse> =>
    apiClient.post('/auth/login', credentials),

  signup: (userData: Partial<SignupRequest> & Pick<SignupRequest, 'name' | 'email' | 'password'>): Promise<LoginResponse> =>
    apiClient.post('/auth/signup', userData),

  getCurrentUser: (): Promise<User> =>
    apiClient.get('/auth/me'),
};
