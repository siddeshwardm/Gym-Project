import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { cn } from '@/lib/utils';
import { Dumbbell, ArrowLeft, Loader2, Mail, CheckCircle, Lock } from 'lucide-react';
import { toast } from 'sonner';
import apiClient from '@/api/client';

interface ApiError {
  response?: {
    data?: {
      detail?: string;
    };
  };
}

interface ForgotPasswordResponse {
  reset_token?: string;
  message?: string;
}

type ForgotPasswordStep = 'email' | 'verify' | 'reset' | 'success';

export default function ForgotPasswordPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState<ForgotPasswordStep>('email');
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleEmailSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim()) {
      toast.error('Please enter your email');
      return;
    }

    setIsLoading(true);
    try {
      const response = await apiClient.post('/auth/forgot-password', { email });
      const data = response as ForgotPasswordResponse;
      
      if (data?.reset_token) {
        // Development mode - token returned
        toast.success('Check your email for the reset code');
        setToken(data.reset_token);
        setStep('reset');
      } else {
        // Production mode - generic message
        toast.success('If an account exists, password reset instructions have been sent');
        setStep('verify');
      }
    } catch (error) {
      const apiError = error as ApiError;
      const errorMessage = apiError?.response?.data?.detail || 'Failed to send reset code';
      toast.error(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleVerifyCode = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token.trim()) {
      toast.error('Please enter the code from your email');
      return;
    }

    setIsLoading(true);
    try {
      // Verify token is valid without consuming it
      await apiClient.post('/auth/verify-reset-token', {
        token,
      });
      
      // If successful, token is valid - move to password reset step
      setStep('reset');
      toast.success('Code verified! Now set your new password');
    } catch (error) {
      const apiError = error as ApiError;
      const errorMessage = apiError?.response?.data?.detail || 'Invalid or expired code';
      toast.error(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!newPassword.trim()) {
      toast.error('Please enter a new password');
      return;
    }

    if (newPassword.length < 8) {
      toast.error('Password must be at least 8 characters');
      return;
    }

    if (newPassword !== confirmPassword) {
      toast.error('Passwords do not match');
      return;
    }

    setIsLoading(true);
    try {
      await apiClient.post('/auth/reset-password', {
        token,
        new_password: newPassword,
      });

      toast.success('Password has been reset successfully');
      setStep('success');
      
      // Redirect to login after 2 seconds
      setTimeout(() => {
        navigate('/login');
      }, 2000);
    } catch (error) {
      const apiError = error as ApiError;
      const errorMessage = apiError?.response?.data?.detail || 'Failed to reset password';
      toast.error(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary/10 via-background to-secondary/10 flex flex-col">
      {/* Back Button */}
      <div className="pt-6 px-6">
        <button
          onClick={() => navigate('/login')}
          className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
          Back to Login
        </button>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col items-center justify-center px-6 py-12">
        {/* Logo */}
        <div className="mb-8 animate-bounce-in">
          <div className="relative">
            <div className="absolute inset-0 bg-primary/30 rounded-full blur-xl animate-pulse-ring" />
            <div className="relative bg-gradient-to-br from-primary to-primary/80 p-5 rounded-full shadow-xl">
              <Dumbbell className="h-12 w-12 text-primary-foreground" />
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="w-full max-w-sm animate-fade-in">
          {step === 'email' && (
            <div>
              <div className="text-center mb-8">
                <div className="bg-primary/10 w-fit mx-auto p-3 rounded-full mb-4">
                  <Mail className="h-6 w-6 text-primary" />
                </div>
                <h1 className="text-2xl font-bold text-foreground mb-2">Forgot Password?</h1>
                <p className="text-muted-foreground text-sm">
                  Enter your email address and we'll send you a code to reset your password
                </p>
              </div>

              <form onSubmit={handleEmailSubmit} className="space-y-4">
                <div>
                  <Label htmlFor="email" className="text-sm font-medium">
                    Email Address
                  </Label>
                  <Input
                    id="email"
                    type="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="mt-1.5 h-12 rounded-xl bg-card"
                    required
                  />
                </div>

                <Button
                  type="submit"
                  disabled={isLoading}
                  className={cn(
                    "w-full h-12 rounded-xl font-semibold text-base transition-all duration-200",
                    "shadow-lg hover:shadow-xl active:scale-[0.98]",
                    "bg-primary text-primary-foreground hover:bg-primary/90"
                  )}
                >
                  {isLoading ? (
                    <>
                      <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                      Sending...
                    </>
                  ) : (
                    'Send Reset Code'
                  )}
                </Button>
              </form>
            </div>
          )}

          {step === 'verify' && (
            <div>
              <div className="text-center mb-8">
                <div className="bg-primary/10 w-fit mx-auto p-3 rounded-full mb-4">
                  <Mail className="h-6 w-6 text-primary" />
                </div>
                <h1 className="text-2xl font-bold text-foreground mb-2">Check Your Email</h1>
                <p className="text-muted-foreground text-sm">
                  We've sent a password reset code to <strong>{email}</strong>
                </p>
              </div>

              <form onSubmit={handleVerifyCode} className="space-y-4">
                <div>
                  <Label htmlFor="token" className="text-sm font-medium">
                    Reset Code
                  </Label>
                  <Input
                    id="token"
                    type="text"
                    placeholder="Enter the code from your email"
                    value={token}
                    onChange={(e) => setToken(e.target.value)}
                    className="mt-1.5 h-12 rounded-xl bg-card"
                    required
                  />
                </div>

                <Button
                  type="submit"
                  className={cn(
                    "w-full h-12 rounded-xl font-semibold text-base transition-all duration-200",
                    "shadow-lg hover:shadow-xl active:scale-[0.98]",
                    "bg-primary text-primary-foreground hover:bg-primary/90"
                  )}
                >
                  Verify Code
                </Button>
              </form>

              <button
                onClick={() => setStep('email')}
                className="mt-4 w-full text-sm text-primary hover:underline"
              >
                Didn't receive the code? Try another email
              </button>
            </div>
          )}

          {step === 'reset' && (
            <div>
              <div className="text-center mb-8">
                <div className="bg-primary/10 w-fit mx-auto p-3 rounded-full mb-4">
                  <Lock className="h-6 w-6 text-primary" />
                </div>
                <h1 className="text-2xl font-bold text-foreground mb-2">Create New Password</h1>
                <p className="text-muted-foreground text-sm">
                  Enter a new password for your account
                </p>
              </div>

              <form onSubmit={handleResetPassword} className="space-y-4">
                <div>
                  <Label htmlFor="newPassword" className="text-sm font-medium">
                    New Password
                  </Label>
                  <Input
                    id="newPassword"
                    type="password"
                    placeholder="••••••••"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    className="mt-1.5 h-12 rounded-xl bg-card"
                    required
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    At least 8 characters
                  </p>
                </div>

                <div>
                  <Label htmlFor="confirmPassword" className="text-sm font-medium">
                    Confirm Password
                  </Label>
                  <Input
                    id="confirmPassword"
                    type="password"
                    placeholder="••••••••"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    className="mt-1.5 h-12 rounded-xl bg-card"
                    required
                  />
                </div>

                <Button
                  type="submit"
                  disabled={isLoading}
                  className={cn(
                    "w-full h-12 rounded-xl font-semibold text-base transition-all duration-200",
                    "shadow-lg hover:shadow-xl active:scale-[0.98]",
                    "bg-primary text-primary-foreground hover:bg-primary/90"
                  )}
                >
                  {isLoading ? (
                    <>
                      <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                      Resetting...
                    </>
                  ) : (
                    'Reset Password'
                  )}
                </Button>
              </form>
            </div>
          )}

          {step === 'success' && (
            <div>
              <div className="text-center">
                <div className="bg-success/10 w-fit mx-auto p-3 rounded-full mb-4">
                  <CheckCircle className="h-6 w-6 text-success" />
                </div>
                <h1 className="text-2xl font-bold text-foreground mb-2">Password Reset</h1>
                <p className="text-muted-foreground text-sm mb-6">
                  Your password has been reset successfully. You can now log in with your new password.
                </p>
                <p className="text-xs text-muted-foreground">
                  Redirecting you to login...
                </p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="pb-8 text-center">
        <p className="text-xs text-muted-foreground">
          © 2024 Gym Management. All rights reserved.
        </p>
      </div>
    </div>
  );
}
