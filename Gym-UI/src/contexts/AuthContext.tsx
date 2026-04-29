import React, { createContext, useContext, useState, useCallback, useEffect } from 'react';
import { authService, type LoginRequest, type SignupRequest } from '@/api/authService';
import type { User, UserRole } from '@/types/gym';
import { toast } from 'sonner';
import DailyWeightPrompt from '@/components/weight/DailyWeightPrompt';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (name: string, email: string, phone_number: string | undefined, password: string, role?: string) => Promise<void>;
  logout: () => void;
  isLoading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing session on mount
  useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem('access_token');
      const savedUser = localStorage.getItem('user');
      
      if (token && savedUser) {
        try {
          // Verify token is still valid by fetching current user
          const currentUser = await authService.getCurrentUser();
          setUser(currentUser);
          localStorage.setItem('user', JSON.stringify(currentUser));
        } catch (error) {
          // Token is invalid, clear storage
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          setUser(null);
        }
      }
      setIsLoading(false);
    };

    checkAuth();
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    setIsLoading(true);
    try {
      const response = await authService.login({ email, password });
      
      // Store token and user
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('user', JSON.stringify(response.user));
      localStorage.setItem('user_id', response.user.id);
      
      setUser(response.user);
      toast.success(`Welcome back, ${response.user.name}!`);
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Invalid credentials';
      toast.error(message);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const signup = useCallback(async (name: string, email: string, phone_number: string | undefined, password: string, role: string = 'member') => {
    setIsLoading(true);
    try {
      const payload = {
        name,
        email,
        password,
        role,
        ...(phone_number && phone_number.trim() && { phone_number }),
      };
      
      const response = await authService.signup(payload);
      
      // Store token and user
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('user', JSON.stringify(response.user));
      localStorage.setItem('user_id', response.user.id);
      
      setUser(response.user);
      toast.success(`Welcome, ${response.user.name}! Your account has been created.`);
    } catch (error) {
      console.error('Signup error:', error);
      let message = 'Failed to create account';
      
      if (error instanceof Error) {
        message = error.message;
      } else if (typeof error === 'object' && error !== null && 'response' in error) {
        const err = error as Record<string, unknown>;
        const response = err.response as Record<string, unknown> | undefined;
        const status = err.response as Record<string, unknown> | undefined;
        
        if (response?.data) {
          const data = response.data as Record<string, unknown>;
          message = (data.detail as string) || (data.message as string) || `Error: ${status}`;
        } else if (err.message) {
          message = err.message as string;
        }
      }
      
      toast.error(message);
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    setUser(null);
    toast.success('Signed out successfully');
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        login,
        signup,
        logout,
        isLoading,
      }}
    >
      {children}
      <DailyWeightPrompt />
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
