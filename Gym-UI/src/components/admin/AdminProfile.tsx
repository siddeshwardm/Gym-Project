import React, { useEffect, useState } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { adminService } from '@/api/adminService';
import { Avatar } from '@/components/mobile/Avatar';
import { Button } from '@/components/ui/button';
import { AdminEditProfile } from '@/components/admin/AdminEditProfile';
import { AdminChangePassword } from '@/components/admin/AdminChangePassword';
import { toast } from 'sonner';
import {
  User,
  Lock,
  Mail,
  Briefcase,
  ChevronRight,
  Loader2,
} from 'lucide-react';

export function AdminProfile() {
  const { user } = useAuth();
  const [showEditProfile, setShowEditProfile] = useState(false);
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleEditProfileSuccess = () => {
    setShowEditProfile(false);
    toast.success('Profile updated successfully');
  };

  const handlePasswordChangeSuccess = () => {
    setShowChangePassword(false);
    toast.success('Password changed successfully');
  };

  return (
    <div className="px-4 py-6 space-y-6">
      {/* Header */}
      <div>
        <p className="text-muted-foreground text-sm">Admin Panel</p>
        <h1 className="text-2xl font-bold text-foreground">Profile</h1>
      </div>

      {/* Profile Card */}
      <div className="bg-card rounded-xl p-6 shadow-sm space-y-4">
        <div className="flex flex-col items-center text-center">
          <Avatar src={user?.avatar} name={user?.name || 'Admin'} size="xl" />
          <h2 className="text-2xl font-bold text-foreground mt-4">{user?.name}</h2>
          <p className="text-muted-foreground text-sm mt-1">{user?.email}</p>
          <span className="mt-3 px-4 py-2 rounded-full bg-secondary/10 text-secondary text-sm font-semibold">
            Administrator
          </span>
        </div>

        {/* Profile Info Grid */}
        <div className="grid grid-cols-1 gap-3 mt-6 pt-6 border-t border-border">
          <div className="flex items-center gap-3">
            <Mail className="h-5 w-5 text-secondary" />
            <div className="flex-1">
              <p className="text-xs text-muted-foreground">Email</p>
              <p className="text-foreground font-medium">{user?.email}</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Briefcase className="h-5 w-5 text-secondary" />
            <div className="flex-1">
              <p className="text-xs text-muted-foreground">Role</p>
              <p className="text-foreground font-medium capitalize">{user?.role}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="space-y-3">
        <button
          onClick={() => setShowEditProfile(true)}
          className="w-full bg-card rounded-xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow"
        >
          <div className="flex items-center gap-3">
            <User className="h-5 w-5 text-secondary" />
            <div className="text-left">
              <span className="font-medium text-foreground block">Edit Profile</span>
              <span className="text-xs text-muted-foreground">Update your profile information</span>
            </div>
          </div>
          <ChevronRight className="h-5 w-5 text-muted-foreground" />
        </button>

        <button
          onClick={() => setShowChangePassword(true)}
          className="w-full bg-card rounded-xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow"
        >
          <div className="flex items-center gap-3">
            <Lock className="h-5 w-5 text-secondary" />
            <div className="text-left">
              <span className="font-medium text-foreground block">Change Password</span>
              <span className="text-xs text-muted-foreground">Update your password</span>
            </div>
          </div>
          <ChevronRight className="h-5 w-5 text-muted-foreground" />
        </button>
      </div>

      {/* Dialogs */}
      {showEditProfile && (
        <AdminEditProfile
          onClose={() => setShowEditProfile(false)}
          onSuccess={handleEditProfileSuccess}
        />
      )}

      {showChangePassword && (
        <AdminChangePassword
          onClose={() => setShowChangePassword(false)}
          onSuccess={handlePasswordChangeSuccess}
        />
      )}
    </div>
  );
}
