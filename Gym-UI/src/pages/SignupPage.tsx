import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { cn } from '@/lib/utils';
import { Dumbbell, Eye, EyeOff, Loader2, Users, Zap, Shield } from 'lucide-react';

export default function SignupPage() {
  const navigate = useNavigate();
  const { signup, isLoading } = useAuth();
  const [selectedRole, setSelectedRole] = useState<'member' | 'trainer' | 'admin' | null>(null);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone_number: '',
    password: '',
    confirmPassword: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const roles = [
    {
      id: 'member',
      name: 'Member',
      icon: Users,
      description: 'Track workouts, join classes, connect with trainers',
      color: 'from-blue-500 to-blue-600',
    },
    {
      id: 'trainer',
      name: 'Trainer',
      icon: Zap,
      description: 'Manage members, assign workouts, track progress',
      color: 'from-orange-500 to-orange-600',
    },
    {
      id: 'admin',
      name: 'Admin',
      icon: Shield,
      description: 'Manage gym, users, analytics, and system settings',
      color: 'from-purple-500 to-purple-600',
    },
  ] as const;

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!selectedRole) {
      setError('Please select a role');
      return;
    }
    
    // Validation
    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }

    try {
      await signup(
        formData.name,
        formData.email,
        formData.phone_number || undefined,
        formData.password,
        selectedRole
      );
      // Navigation will be handled by the App.tsx based on user role after signup
      navigate('/');
    } catch (error) {
      console.error('Signup error:', error);
      // Error is already handled in AuthContext with toast
      if (error instanceof Error) {
        setError(error.message);
      } else {
        setError('Failed to create account. Please try again.');
      }
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary/10 via-background to-secondary/10 flex flex-col">
      {/* Hero Section */}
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

        {/* Title */}
        <div className="text-center mb-10 animate-fade-in">
          <h1 className="text-3xl font-bold text-foreground mb-2">Join FitTrack</h1>
          <p className="text-muted-foreground">Choose your role to get started</p>
        </div>

        {/* Role Selection */}
        {!selectedRole ? (
          <div className="w-full max-w-4xl animate-fade-in">
            <div className="grid md:grid-cols-3 gap-4 px-4">
              {roles.map((role) => {
                const Icon = role.icon;
                return (
                  <button
                    key={role.id}
                    onClick={() => setSelectedRole(role.id)}
                    className={cn(
                      'p-6 rounded-2xl border-2 transition-all duration-300 transform hover:scale-105',
                      'text-left group cursor-pointer',
                      selectedRole === role.id
                        ? `border-primary bg-primary/10`
                        : 'border-muted bg-card hover:border-primary/50 hover:bg-primary/5'
                    )}
                  >
                    <div className={cn('inline-block p-3 rounded-lg bg-gradient-to-br', role.color, 'text-white mb-3')}>
                      <Icon className="h-6 w-6" />
                    </div>
                    <h3 className="text-lg font-semibold text-foreground mb-1">{role.name}</h3>
                    <p className="text-sm text-muted-foreground">{role.description}</p>
                  </button>
                );
              })}
            </div>
          </div>
        ) : (
          /* Signup Form */
          <div className="w-full max-w-sm animate-fade-in" style={{ animationDelay: '0.1s' }}>
            <button
              onClick={() => setSelectedRole(null)}
              className="mb-6 text-sm text-primary hover:text-primary/80 transition-colors flex items-center gap-2"
            >
              ← Back to role selection
            </button>

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Error Alert */}
              {error && (
                <div className="p-3 rounded-lg bg-destructive/10 border border-destructive/30 text-destructive text-sm">
                  {error}
                </div>
              )}

              {/* Selected Role Display */}
              <div className="p-4 rounded-xl bg-primary/10 border border-primary/20 mb-6">
                <p className="text-sm text-muted-foreground">Creating account as:</p>
                <p className="text-lg font-semibold text-foreground capitalize">{selectedRole}</p>
              </div>

              {/* Name */}
              <div>
                <Label htmlFor="name" className="text-sm font-medium">
                  Full Name
                </Label>
                <Input
                  id="name"
                  name="name"
                  type="text"
                  placeholder="John Doe"
                  value={formData.name}
                  onChange={handleChange}
                  className="mt-1.5 h-12 rounded-xl bg-card"
                  required
                />
              </div>

              {/* Email */}
              <div>
                <Label htmlFor="email" className="text-sm font-medium">
                  Email
                </Label>
                <Input
                  id="email"
                  name="email"
                  type="email"
                  placeholder="you@example.com"
                  value={formData.email}
                  onChange={handleChange}
                  className="mt-1.5 h-12 rounded-xl bg-card"
                  required
                />
              </div>

              {/* Phone */}
              <div>
                <Label htmlFor="phone_number" className="text-sm font-medium">
                  Phone Number (Optional)
                </Label>
                <Input
                  id="phone_number"
                  name="phone_number"
                  type="tel"
                  placeholder="+1 (555) 000-0000"
                  value={formData.phone_number}
                  onChange={handleChange}
                  className="mt-1.5 h-12 rounded-xl bg-card"
                />
              </div>

              {/* Password */}
              <div>
                <Label htmlFor="password" className="text-sm font-medium">
                  Password
                </Label>
                <div className="relative mt-1.5">
                  <Input
                    id="password"
                    name="password"
                    type={showPassword ? 'text' : 'password'}
                    placeholder="••••••••"
                    value={formData.password}
                    onChange={handleChange}
                    className="h-12 rounded-xl bg-card pr-12"
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                  </button>
                </div>
              </div>

              {/* Confirm Password */}
              <div>
                <Label htmlFor="confirmPassword" className="text-sm font-medium">
                  Confirm Password
                </Label>
                <div className="relative mt-1.5">
                  <Input
                    id="confirmPassword"
                    name="confirmPassword"
                    type={showConfirmPassword ? 'text' : 'password'}
                    placeholder="••••••••"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    className="h-12 rounded-xl bg-card pr-12"
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {showConfirmPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                  </button>
                </div>
              </div>

              {/* Submit Button */}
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
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                    Creating account...
                  </>
                ) : (
                  'Create Account'
                )}
              </Button>

              {/* Login Link */}
              <div className="text-center pt-4">
                <p className="text-sm text-muted-foreground">
                  Already have an account?{' '}
                  <Link to="/login" className="font-semibold text-primary hover:text-primary/80 transition-colors">
                    Sign In
                  </Link>
                </p>
              </div>
            </form>
          </div>
        )}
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
