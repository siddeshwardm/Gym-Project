import React, { useEffect, useState } from 'react';
import { adminService, type UserProfileResponse } from '@/api/adminService';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Avatar } from '@/components/mobile/Avatar';
import { StatusBadge } from '@/components/mobile/StatusBadge';
import { toast } from 'sonner';
import {
  Loader2,
  X,
  Mail,
  Phone,
  Calendar,
  Crown,
  UserCheck,
  AlertCircle,
  Heart,
  Activity,
  User,
  ArrowLeft,
  Trash2,
  Shield,
} from 'lucide-react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { format } from 'date-fns';

interface UserProfileViewProps {
  userId: string;
  onClose: () => void;
  onDelete?: () => void;
}

// Helper function to safely format dates
const formatDate = (dateValue: any, pattern: string = 'MMM dd, yyyy'): string => {
  try {
    if (!dateValue) return 'N/A';
    const date = new Date(dateValue);
    if (isNaN(date.getTime())) return 'N/A';
    return format(date, pattern);
  } catch (error) {
    return 'N/A';
  }
};

export function UserProfileView({ userId, onClose, onDelete }: UserProfileViewProps) {
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState<UserProfileResponse | null>(null);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [approving, setApproving] = useState(false);

  useEffect(() => {
    loadProfile();
  }, [userId]);

  const loadProfile = async () => {
    setLoading(true);
    try {
      const data = await adminService.getUserProfile(userId);
      setProfile(data);
    } catch (error: any) {
      toast.error('Failed to load profile', {
        description: error.response?.data?.detail || 'Please try again',
      });
      console.error('Error loading profile:', error);
      onClose();
    } finally {
      setLoading(false);
    }
  };

  const handleToggleActive = async () => {
    if (!profile) return;
    try {
      const result = await adminService.toggleUserActive(userId);
      setProfile({ ...profile, is_active: result.is_active });
      toast.success(result.message);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to update user');
    }
  };

  const handleApproveTrainer = async () => {
    if (!profile) return;
    setApproving(true);
    try {
      // Call the specific API to approve the trainer
      await adminService.approveTrainer(userId);
      setProfile({ ...profile, is_approved: true });
      toast.success('Trainer approved successfully');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to approve trainer');
    } finally {
      setApproving(false);
    }
  };

  const handleDeleteUser = async () => {
    try {
      await adminService.deleteUser(userId);
      toast.success('User deleted successfully');
      setShowDeleteDialog(false);
      onDelete?.();
      onClose();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to delete user');
    }
  };

  if (loading) {
    return (
      <div className="fixed inset-0 bg-background z-50 flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-secondary" />
      </div>
    );
  }

  if (!profile) {
    return null;
  }

  return (
    <div className="fixed inset-0 bg-background z-50 overflow-y-auto">
      {/* Header */}
      <div className="sticky top-0 bg-background/95 backdrop-blur-sm border-b border-border z-10">
        <div className="px-4 py-3 flex items-center justify-between">
          <button
            onClick={onClose}
            className="p-2 rounded-lg hover:bg-muted transition-colors"
          >
            <ArrowLeft className="h-5 w-5 text-foreground" />
          </button>
          <h1 className="text-lg font-semibold text-foreground">User Profile</h1>
          <div className="w-10" /> {/* Spacer for centering */}
        </div>
      </div>

      {/* Profile Content */}
      <div className="px-4 py-6 space-y-6 pb-24">
        {/* Profile Header */}
        <div className="flex flex-col items-center text-center">
          <Avatar
            src={profile.avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${profile.name}`}
            name={profile.name}
            size="xl"
            online={profile.is_active}
          />
          <h2 className="text-2xl font-bold text-foreground mt-4">{profile.name}</h2>
          <p className="text-muted-foreground">{profile.email}</p>
          <div className="flex items-center gap-2 mt-2">
            <span className="px-3 py-1 rounded-full bg-secondary/10 text-secondary text-sm font-medium capitalize">
              {profile.role}
            </span>
            <StatusBadge status={profile.is_active ? 'active' : 'inactive'} />
            {profile.role === 'trainer' && (
              <StatusBadge status={profile.is_approved ? 'approved' : 'pending'} />
            )}
          </div>
        </div>

        {/* Quick Stats */}
        <Card className="p-4 space-y-3">
          {profile.phone_number && (
            <div className="flex items-center gap-3">
              <Phone className="h-5 w-5 text-muted-foreground" />
              <div>
                <p className="text-xs text-muted-foreground">Phone Number</p>
                <p className="text-sm font-medium text-foreground">{profile.phone_number}</p>
              </div>
            </div>
          )}
          <div className="flex items-center gap-3">
            <Calendar className="h-5 w-5 text-muted-foreground" />
            <div>
              <p className="text-xs text-muted-foreground">Joined</p>
              <p className="text-sm font-medium text-foreground">
                {formatDate(profile.created_at, 'MMM dd, yyyy')}
              </p>
            </div>
          </div>
          {profile.membership_plan && (
            <div className="flex items-center gap-3">
              <Crown className="h-5 w-5 text-muted-foreground" />
              <div>
                <p className="text-xs text-muted-foreground">Membership</p>
                <p className="text-sm font-medium text-foreground capitalize">
                  {profile.membership_plan.tier}
                </p>
              </div>
            </div>
          )}
          {profile.assigned_trainer && (
            <div className="flex items-center gap-3">
              <UserCheck className="h-5 w-5 text-muted-foreground" />
              <div>
                <p className="text-xs text-muted-foreground">Assigned Trainer</p>
                <p className="text-sm font-medium text-foreground">
                  {profile.assigned_trainer.name}
                </p>
              </div>
            </div>
          )}
        </Card>

        {/* Tabbed Content */}
        <Tabs defaultValue="medical" className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="medical">Medical</TabsTrigger>
            <TabsTrigger value="physical">Physical</TabsTrigger>
            <TabsTrigger value="emergency">Emergency</TabsTrigger>
          </TabsList>

          {/* Medical Profile Tab */}
          <TabsContent value="medical" className="space-y-4 mt-4">
            <Card className="p-4 space-y-4">
              <div className="flex items-center gap-2">
                <Heart className="h-5 w-5 text-secondary" />
                <h3 className="text-lg font-semibold text-foreground">Medical Information</h3>
              </div>

              {profile.medical_profile ? (
                <>
                  {/* Medical Conditions */}
                  <div>
                    <p className="text-sm font-medium text-foreground mb-2">Medical Conditions</p>
                    {profile.medical_profile.medical_conditions.length > 0 ? (
                      <div className="flex flex-wrap gap-2">
                        {profile.medical_profile.medical_conditions.map((condition, idx) => (
                          <span
                            key={idx}
                            className="px-2 py-1 rounded-full bg-destructive/10 text-destructive text-xs font-medium"
                          >
                            {condition}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="text-sm text-muted-foreground">No conditions reported</p>
                    )}
                  </div>

                  {/* Current Medications */}
                  <div>
                    <p className="text-sm font-medium text-foreground mb-2">Current Medications</p>
                    <p className="text-sm text-muted-foreground">
                      {profile.medical_profile.current_medications || 'None'}
                    </p>
                  </div>

                  {/* Allergies */}
                  <div>
                    <p className="text-sm font-medium text-foreground mb-2">Allergies</p>
                    {profile.medical_profile.allergies ? (
                      <div className="flex items-start gap-2 p-3 rounded-lg bg-amber-500/10 border border-amber-500/20">
                        <AlertCircle className="h-4 w-4 text-amber-600 mt-0.5" />
                        <p className="text-sm text-amber-700">{profile.medical_profile.allergies}</p>
                      </div>
                    ) : (
                      <p className="text-sm text-muted-foreground">No allergies reported</p>
                    )}
                  </div>

                  {/* Previous Injuries */}
                  <div>
                    <p className="text-sm font-medium text-foreground mb-2">Previous Injuries</p>
                    {profile.medical_profile.injuries.length > 0 ? (
                      <ul className="space-y-1">
                        {profile.medical_profile.injuries.map((injury, idx) => (
                          <li key={idx} className="text-sm text-muted-foreground flex items-start gap-2">
                            <span className="text-secondary mt-1">•</span>
                            <span>{injury}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-sm text-muted-foreground">No injuries reported</p>
                    )}
                  </div>

                  <div className="pt-2 border-t border-border">
                    <p className="text-xs text-muted-foreground flex items-center gap-1">
                      <Shield className="h-3 w-3" />
                      This information is confidential
                    </p>
                  </div>
                </>
              ) : (
                <div className="text-center py-8">
                  <AlertCircle className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No medical profile available</p>
                </div>
              )}
            </Card>
          </TabsContent>

          {/* Physical Stats Tab */}
          <TabsContent value="physical" className="space-y-4 mt-4">
            <Card className="p-4 space-y-4">
              <div className="flex items-center gap-2">
                <Activity className="h-5 w-5 text-secondary" />
                <h3 className="text-lg font-semibold text-foreground">Physical Statistics</h3>
              </div>

              {profile.physical_stats ? (
                <>
                  <div className="grid grid-cols-2 gap-4">
                    {/* Height */}
                    <div className="p-3 rounded-lg bg-muted">
                      <p className="text-xs text-muted-foreground mb-1">Height</p>
                      <p className="text-lg font-semibold text-foreground">
                        {profile.physical_stats.height} cm
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {(profile.physical_stats.height / 30.48).toFixed(1)} ft
                      </p>
                    </div>

                    {/* Weight */}
                    <div className="p-3 rounded-lg bg-muted">
                      <p className="text-xs text-muted-foreground mb-1">Weight</p>
                      <p className="text-lg font-semibold text-foreground">
                        {profile.physical_stats.weight} kg
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {(profile.physical_stats.weight * 2.20462).toFixed(1)} lbs
                      </p>
                    </div>

                    {/* BMI */}
                    <div className="p-3 rounded-lg bg-muted">
                      <p className="text-xs text-muted-foreground mb-1">BMI</p>
                      <p className="text-lg font-semibold text-foreground">
                        {(
                          profile.physical_stats.weight /
                          ((profile.physical_stats.height / 100) ** 2)
                        ).toFixed(1)}
                      </p>
                      <p className="text-xs text-green-600">Normal</p>
                    </div>

                    {/* Blood Group */}
                    <div className="p-3 rounded-lg bg-muted">
                      <p className="text-xs text-muted-foreground mb-1">Blood Group</p>
                      <p className="text-lg font-semibold text-foreground">
                        {profile.physical_stats.blood_group}
                      </p>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4 pt-4 border-t border-border">
                    {/* Gender */}
                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Gender</p>
                      <p className="text-sm font-medium text-foreground capitalize">
                        {profile.physical_stats.gender}
                      </p>
                    </div>

                    {/* Date of Birth */}
                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Date of Birth</p>
                      <p className="text-sm font-medium text-foreground">
                        {formatDate(profile.physical_stats.date_of_birth, 'MMM dd, yyyy')}
                      </p>
                    </div>

                    {/* Age */}
                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Age</p>
                      <p className="text-sm font-medium text-foreground">
                        {new Date().getFullYear() -
                          new Date(profile.physical_stats.date_of_birth).getFullYear()}{' '}
                        years
                      </p>
                    </div>
                  </div>
                </>
              ) : (
                <div className="text-center py-8">
                  <AlertCircle className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No physical stats available</p>
                </div>
              )}
            </Card>
          </TabsContent>

          {/* Emergency Contact Tab */}
          <TabsContent value="emergency" className="space-y-4 mt-4">
            <Card className="p-4 space-y-4">
              <div className="flex items-center gap-2">
                <Phone className="h-5 w-5 text-secondary" />
                <h3 className="text-lg font-semibold text-foreground">Emergency Contact</h3>
              </div>

              {profile.emergency_contact ? (
                <>
                  <div className="space-y-3">
                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Full Name</p>
                      <p className="text-base font-medium text-foreground">
                        {profile.emergency_contact.full_name}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Relationship</p>
                      <p className="text-base font-medium text-foreground capitalize">
                        {profile.emergency_contact.relationship}
                      </p>
                    </div>

                    <div>
                      <p className="text-xs text-muted-foreground mb-1">Phone Number</p>
                      <p className="text-base font-medium text-foreground">
                        {profile.emergency_contact.phone_number}
                      </p>
                    </div>
                  </div>

                  <div className="flex gap-3 pt-4">
                    <Button
                      className="flex-1 h-12 rounded-xl"
                      onClick={() => {
                        window.location.href = `tel:${profile.emergency_contact?.phone_number}`;
                      }}
                    >
                      <Phone className="h-5 w-5 mr-2" />
                      Call Now
                    </Button>
                    <Button
                      variant="outline"
                      className="flex-1 h-12 rounded-xl"
                      onClick={() => {
                        window.location.href = `sms:${profile.emergency_contact?.phone_number}`;
                      }}
                    >
                      Send Message
                    </Button>
                  </div>
                </>
              ) : (
                <div className="text-center py-8">
                  <AlertCircle className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
                  <p className="text-muted-foreground">No emergency contact available</p>
                </div>
              )}
            </Card>
          </TabsContent>
        </Tabs>

        {/* Action Buttons */}
        <div className="space-y-3">
          {profile.role === 'trainer' && !profile.is_approved && (
            <Button
              onClick={handleApproveTrainer}
              disabled={approving}
              className="w-full h-12 rounded-xl bg-green-600 hover:bg-green-700 text-white font-bold"
            >
              {approving ? <Loader2 className="h-5 w-5 animate-spin mr-2" /> : <UserCheck className="h-5 w-5 mr-2" />}
              Approve Trainer Account
            </Button>
          )}

          <Button
            onClick={handleToggleActive}
            variant="outline"
            className="w-full h-12 rounded-xl"
          >
            {profile.is_active ? 'Deactivate User' : 'Activate User'}
          </Button>

          <Button
            onClick={() => setShowDeleteDialog(true)}
            variant="destructive"
            className="w-full h-12 rounded-xl"
          >
            <Trash2 className="h-5 w-5 mr-2" />
            Delete User
          </Button>
        </div>
      </div>

      {/* Delete Confirmation Dialog */}
      {showDeleteDialog && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <Card className="max-w-md w-full p-6 space-y-4">
            <div className="flex items-center gap-3">
              <div className="p-3 rounded-full bg-destructive/10">
                <AlertCircle className="h-6 w-6 text-destructive" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-foreground">Delete User</h2>
                <p className="text-sm text-muted-foreground">This action cannot be undone</p>
              </div>
            </div>

            <div className="bg-muted rounded-xl p-4">
              <p className="text-foreground mb-2">Are you sure you want to delete this user?</p>
              <div className="flex items-center gap-3">
                <Avatar
                  src={profile.avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${profile.name}`}
                  name={profile.name}
                  size="md"
                />
                <div>
                  <p className="font-medium text-foreground">{profile.name}</p>
                  <p className="text-sm text-muted-foreground">{profile.email}</p>
                </div>
              </div>
            </div>

            <div className="flex gap-3">
              <Button
                variant="outline"
                onClick={() => setShowDeleteDialog(false)}
                className="flex-1 h-12 rounded-xl"
              >
                Cancel
              </Button>
              <Button
                onClick={handleDeleteUser}
                className="flex-1 h-12 rounded-xl bg-destructive text-destructive-foreground hover:bg-destructive/90"
              >
                Delete
              </Button>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
