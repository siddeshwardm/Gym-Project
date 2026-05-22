import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { trainerService, type MemberProfileResponse } from '@/api/trainerService';
import { TrainerEditProfile } from '@/components/trainer/TrainerEditProfile';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { Loader2, Edit2, Mail, Phone, FileText, MapPin, User } from 'lucide-react';

interface ExtendedProfile extends MemberProfileResponse {
  bio?: string;
  address?: string;
}

export function TrainerProfileView() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState<ExtendedProfile | null>(null);
  const [showEditModal, setShowEditModal] = useState(false);

  useEffect(() => {
    loadProfile();
  }, []);

  const loadProfile = async () => {
    setLoading(true);
    try {
      const data = await trainerService.getMyProfile();
      setProfile(data);
    } catch (error) {
      toast.error('Failed to load profile');
      console.error('Error loading profile:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <p className="text-muted-foreground mb-4">Failed to load profile</p>
          <Button onClick={() => loadProfile()}>Retry</Button>
        </div>
      </div>
    );
  }

  if (showEditModal) {
    return (
      <TrainerEditProfile
        onClose={() => setShowEditModal(false)}
        onSuccess={() => {
          setShowEditModal(false);
          loadProfile();
        }}
      />
    );
  }

  return (
    <div className="min-h-screen bg-background p-4 md:p-8">
      <div className="max-w-2xl mx-auto">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-3xl font-bold">My Profile</h1>
          <Button
            onClick={() => setShowEditModal(true)}
            className="gap-2"
            size="lg"
          >
            <Edit2 className="w-4 h-4" />
            Edit Profile
          </Button>
        </div>

        <Card className="p-6 space-y-6">
          {/* Name */}
          <div className="flex items-start gap-4">
            <User className="w-5 h-5 text-muted-foreground mt-1" />
            <div className="flex-1">
              <p className="text-sm font-medium text-muted-foreground">Name</p>
              <p className="text-lg font-semibold">{profile.name || 'Not provided'}</p>
            </div>
          </div>

          {/* Email */}
          <div className="flex items-start gap-4">
            <Mail className="w-5 h-5 text-muted-foreground mt-1" />
            <div className="flex-1">
              <p className="text-sm font-medium text-muted-foreground">Email</p>
              <p className="text-lg font-semibold break-all">{profile.email || 'Not provided'}</p>
            </div>
          </div>

          {/* Phone */}
          <div className="flex items-start gap-4">
            <Phone className="w-5 h-5 text-muted-foreground mt-1" />
            <div className="flex-1">
              <p className="text-sm font-medium text-muted-foreground">Phone Number</p>
              <p className="text-lg font-semibold">{profile.phone_number || 'Not provided'}</p>
            </div>
          </div>

          {/* Bio */}
          {profile.bio && (
            <div className="flex items-start gap-4">
              <FileText className="w-5 h-5 text-muted-foreground mt-1" />
              <div className="flex-1">
                <p className="text-sm font-medium text-muted-foreground">Bio</p>
                <p className="text-base whitespace-pre-wrap">{profile.bio}</p>
              </div>
            </div>
          )}

          {/* Address */}
          {profile.address && (
            <div className="flex items-start gap-4">
              <MapPin className="w-5 h-5 text-muted-foreground mt-1" />
              <div className="flex-1">
                <p className="text-sm font-medium text-muted-foreground">Address</p>
                <p className="text-base">{profile.address}</p>
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
