import React, { useState } from 'react';
import { adminService, type ChangePasswordRequest } from '@/api/adminService';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card } from '@/components/ui/card';
import { toast } from 'sonner';
import { Loader2, Lock, X, Shield, Check } from 'lucide-react';
import { Label } from '@/components/ui/label';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface AdminChangePasswordProps {
  onClose: () => void;
  onSuccess: () => void;
}

export function AdminChangePassword({ onClose, onSuccess }: AdminChangePasswordProps) {
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState<ChangePasswordRequest>({
    current_password: '',
    new_password: '',
    confirm_password: '',
  });

  // Password validation
  const validatePassword = (password: string) => {
    const validations = {
      length: password.length >= 8,
      uppercase: /[A-Z]/.test(password),
      lowercase: /[a-z]/.test(password),
      number: /[0-9]/.test(password),
    };
    return validations;
  };

  const passwordValidations = validatePassword(formData.new_password);
  const isPasswordValid = Object.values(passwordValidations).every(Boolean);
  const passwordsMatch = formData.new_password === formData.confirm_password;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // Client-side validation
    if (!isPasswordValid) {
      toast.error('Invalid Password', {
        description: 'Password does not meet requirements',
      });
      return;
    }

    if (!passwordsMatch) {
      toast.error('Passwords Don\'t Match', {
        description: 'New password and confirmation must match',
      });
      return;
    }

    setSaving(true);

    try {
      await adminService.changePassword(formData);
      toast.success('Password Changed', {
        description: 'Your password has been changed successfully',
      });
      setFormData({
        current_password: '',
        new_password: '',
        confirm_password: '',
      });
      onSuccess();
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Failed to change password';
      toast.error('Change Failed', {
        description: errorMessage,
      });
      console.error('Error changing password:', error);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <Card className="max-w-md w-full p-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-2">
            <Shield className="h-5 w-5 text-secondary" />
            <h2 className="text-xl font-bold text-foreground">Change Password</h2>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-muted transition-colors"
          >
            <X className="h-5 w-5 text-muted-foreground" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Current Password */}
          <div className="space-y-2">
            <Label htmlFor="current_password">Current Password</Label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              <Input
                id="current_password"
                type="password"
                value={formData.current_password}
                onChange={(e) => setFormData({ ...formData, current_password: e.target.value })}
                placeholder="Enter current password"
                className="pl-10 h-12 rounded-xl"
                required
              />
            </div>
          </div>

          {/* New Password */}
          <div className="space-y-2">
            <Label htmlFor="new_password">New Password</Label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              <Input
                id="new_password"
                type="password"
                value={formData.new_password}
                onChange={(e) => setFormData({ ...formData, new_password: e.target.value })}
                placeholder="Enter new password"
                className="pl-10 h-12 rounded-xl"
                required
                minLength={8}
              />
            </div>

            {/* Password Requirements */}
            {formData.new_password && (
              <div className="space-y-1 mt-2">
                <div className={`flex items-center gap-2 text-xs ${passwordValidations.length ? 'text-green-600' : 'text-muted-foreground'}`}>
                  {passwordValidations.length ? <Check className="h-3 w-3" /> : <span className="h-3 w-3">•</span>}
                  <span>At least 8 characters</span>
                </div>
                <div className={`flex items-center gap-2 text-xs ${passwordValidations.uppercase ? 'text-green-600' : 'text-muted-foreground'}`}>
                  {passwordValidations.uppercase ? <Check className="h-3 w-3" /> : <span className="h-3 w-3">•</span>}
                  <span>One uppercase letter</span>
                </div>
                <div className={`flex items-center gap-2 text-xs ${passwordValidations.lowercase ? 'text-green-600' : 'text-muted-foreground'}`}>
                  {passwordValidations.lowercase ? <Check className="h-3 w-3" /> : <span className="h-3 w-3">•</span>}
                  <span>One lowercase letter</span>
                </div>
                <div className={`flex items-center gap-2 text-xs ${passwordValidations.number ? 'text-green-600' : 'text-muted-foreground'}`}>
                  {passwordValidations.number ? <Check className="h-3 w-3" /> : <span className="h-3 w-3">•</span>}
                  <span>One number</span>
                </div>
              </div>
            )}
          </div>

          {/* Confirm Password */}
          <div className="space-y-2">
            <Label htmlFor="confirm_password">Confirm New Password</Label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              <Input
                id="confirm_password"
                type="password"
                value={formData.confirm_password}
                onChange={(e) => setFormData({ ...formData, confirm_password: e.target.value })}
                placeholder="Confirm new password"
                className="pl-10 h-12 rounded-xl"
                required
              />
            </div>
            {formData.confirm_password && !passwordsMatch && (
              <p className="text-xs text-destructive">Passwords do not match</p>
            )}
            {formData.confirm_password && passwordsMatch && (
              <p className="text-xs text-green-600 flex items-center gap-1">
                <Check className="h-3 w-3" />
                Passwords match
              </p>
            )}
          </div>

          {/* Security Notice */}
          <Alert>
            <Shield className="h-4 w-4" />
            <AlertDescription className="text-xs">
              After changing your password, you'll remain logged in on this device.
            </AlertDescription>
          </Alert>

          {/* Action Buttons */}
          <div className="flex gap-3 pt-4">
            <Button
              type="button"
              variant="outline"
              onClick={onClose}
              className="flex-1 h-12 rounded-xl"
              disabled={saving}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              disabled={saving || !isPasswordValid || !passwordsMatch}
              className="flex-1 h-12 rounded-xl bg-secondary text-secondary-foreground"
            >
              {saving ? (
                <>
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Changing...
                </>
              ) : (
                <>
                  <Shield className="h-5 w-5 mr-2" />
                  Change Password
                </>
              )}
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
}

