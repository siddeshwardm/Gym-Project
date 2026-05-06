import React, { useEffect, useState } from 'react';
import { Routes, Route, Navigate, Link } from 'react-router-dom';
import { MobileLayout } from '@/components/mobile/MobileLayout';
import { BottomNav } from '@/components/mobile/BottomNav';
import { RoleBasedNavigation } from '@/components/RoleBasedNavigation';
import { TrainerEditProfile } from '@/components/trainer/TrainerEditProfile';
import { TrainerProfilePage } from './TrainerProfilePage';
import { AddMemberModal } from '@/components/trainer/AddMemberModal';
import { NotificationsModal } from '@/components/Notifications';
import { useAuth } from '@/contexts/AuthContext';
import { Avatar } from '@/components/mobile/Avatar';
import { StatCard } from '@/components/mobile/StatCard';
import { CircularProgress } from '@/components/mobile/CircularProgress';
import { MemberCard } from '@/components/mobile/MemberCard';
import { Button } from '@/components/ui/button';
import { trainerService, type TrainerDashboardResponse, type TrainerMember } from '@/api/trainerService';
import { toast } from 'sonner';
import {
  Home,
  Users,
  PlusCircle,
  ClipboardList,
  Settings,
  Bell,
  TrendingUp,
  CheckCircle,
  Clock,
  Dumbbell,
  ChevronRight,
  Calendar,
  User,
  Loader2,
  Activity,
  Target,
  Award,
  ArrowLeft,
} from 'lucide-react';
import type { Category } from '@/types/gym';

const navItems = [
  { icon: Home, label: 'Home', path: '/trainer' },
  { icon: Users, label: 'Members', path: '/trainer/members' },
  { icon: PlusCircle, label: 'Assign', path: '/trainer/assign' },
  { icon: ClipboardList, label: 'Tasks', path: '/trainer/assignments' },
  { icon: Settings, label: 'Settings', path: '/trainer/settings' },
];

function TrainerDashboard() {
  const { user } = useAuth();
  const [dashboard, setDashboard] = useState<TrainerDashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const data = await trainerService.getDashboard();
        setDashboard(data);
      } catch (error) {
        console.error('Failed to fetch dashboard:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="px-4 py-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <p className="text-muted-foreground text-sm">Good morning,</p>
          <h1 className="text-2xl font-bold text-foreground">
            {dashboard?.trainer_name?.split(' ')[0] || user?.name?.split(' ')[0]} 🏋️
          </h1>
        </div>
        <div className="flex items-center gap-3">
          <button className="relative p-2 rounded-full bg-card shadow-sm">
            <Bell className="h-5 w-5 text-muted-foreground" />
            <span className="absolute top-1 right-1 w-2 h-2 bg-primary rounded-full" />
          </button>
          <Avatar src={user?.avatar} name={user?.name || 'User'} size="md" />
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-3">
        <StatCard
          icon={Users}
          label="Assigned Members"
          value={dashboard?.total_assigned_members || 0}
          variant="primary"
        />
        <StatCard
          icon={Dumbbell}
          label="Total Workouts"
          value={dashboard?.total_assigned_workouts || 0}
          variant="secondary"
        />
        <StatCard
          icon={Clock}
          label="Pending"
          value={dashboard?.pending_workouts || 0}
          variant="warning"
        />
        <StatCard
          icon={CheckCircle}
          label="Completed"
          value={dashboard?.completed_workouts || 0}
          variant="success"
        />
      </div>

      {/* Completion Rate */}
      <div className="bg-card rounded-2xl p-5 shadow-md">
        <h3 className="text-sm font-medium text-muted-foreground mb-4">Completion Rate</h3>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-3xl font-bold text-foreground">
              {dashboard?.completion_rate?.toFixed(1) || 0}%
            </p>
            <div className="flex items-center gap-1 text-success text-sm mt-1">
              <TrendingUp className="h-4 w-4" />
              <span>Keep it up!</span>
            </div>
          </div>
          <CircularProgress value={dashboard?.completion_rate || 0} size="lg" variant="primary" />
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-2 gap-3">
        <Link to="/trainer/assign">
          <Button className="w-full h-14 rounded-xl bg-primary text-primary-foreground font-semibold">
            <PlusCircle className="h-5 w-5 mr-2" />
            Assign Workout
          </Button>
        </Link>
        <Link to="/trainer/members">
          <Button variant="outline" className="w-full h-14 rounded-xl font-semibold">
            <Users className="h-5 w-5 mr-2" />
            View Members
          </Button>
        </Link>
      </div>

      {/* Today's Schedule */}
      <div>
        <h3 className="text-lg font-semibold text-foreground mb-3">Today's Schedule</h3>
        <div className="space-y-3">
          {dashboard?.today_scheduled_workouts ? (
            <div className="bg-card rounded-xl p-4 flex items-center justify-between shadow-sm">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-primary/10">
                  <Calendar className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <p className="font-medium text-foreground">
                    {dashboard.today_scheduled_workouts} workouts scheduled
                  </p>
                  <p className="text-sm text-muted-foreground">For today</p>
                </div>
              </div>
              <ChevronRight className="h-5 w-5 text-muted-foreground" />
            </div>
          ) : (
            <div className="bg-card rounded-xl p-4 text-center text-muted-foreground">
              No workouts scheduled for today
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function TrainerMembers() {
  const [members, setMembers] = useState<TrainerMember[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedMember, setSelectedMember] = useState<TrainerMember | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    const fetchMembers = async () => {
      try {
        const response = await trainerService.getMyMembers();
        setMembers(response.members || []);
      } catch (error) {
        console.error('Failed to fetch members:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchMembers();
  }, []);

  const filteredMembers = members.filter(m =>
    m.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    m.email.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  if (selectedMember) {
    return <MemberProgressView member={selectedMember} onBack={() => setSelectedMember(null)} />;
  }

  return (
    <div className="px-4 py-6 space-y-4">
      <h1 className="text-2xl font-bold text-foreground">My Members</h1>

      {/* Search Bar */}
      <div className="relative">
        <input
          type="text"
          placeholder="Search members..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full h-12 pl-4 pr-10 rounded-xl bg-card border-0 focus:ring-2 focus:ring-primary text-foreground placeholder:text-muted-foreground"
        />
      </div>

      <div className="space-y-3">
        {filteredMembers.length > 0 ? (
          filteredMembers.map((member) => (
            <button
              key={member.id}
              onClick={() => setSelectedMember(member)}
              className="w-full bg-card rounded-xl p-4 shadow-sm hover:shadow-md transition-shadow"
            >
              <div className="flex items-center gap-3">
                <Avatar
                  src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${member.name}`}
                  name={member.name}
                  size="md"
                />
                <div className="flex-1 text-left">
                  <p className="font-medium text-foreground">{member.name}</p>
                  <p className="text-sm text-muted-foreground">{member.email}</p>
                </div>
                <ChevronRight className="h-5 w-5 text-muted-foreground" />
              </div>
            </button>
          ))
        ) : (
          <div className="bg-card rounded-2xl p-8 text-center">
            <Users className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
            <p className="text-muted-foreground">
              {searchQuery ? 'No members found' : 'No members assigned yet'}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

function MemberProgressView({ member, onBack }: { member: TrainerMember; onBack: () => void }) {
  const [progress, setProgress] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchProgress = async () => {
      try {
        const data = await trainerService.getMemberProgress(member.id);
        setProgress(data);
      } catch (error) {
        console.error('Failed to fetch member progress:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchProgress();
  }, [member.id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="px-4 py-6 space-y-6">
      {/* Header with Back Button */}
      <div className="flex items-center gap-3">
        <button
          onClick={onBack}
          className="p-2 rounded-lg hover:bg-muted -ml-2"
        >
          <ArrowLeft className="h-5 w-5 text-foreground" />
        </button>
        <h1 className="text-2xl font-bold text-foreground">Member Progress</h1>
      </div>

      {/* Member Info Card */}
      <div className="bg-card rounded-2xl p-5 shadow-md">
        <div className="flex items-center gap-4">
          <Avatar
            src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${member.name}`}
            name={member.name}
            size="lg"
          />
          <div className="flex-1">
            <h2 className="text-xl font-bold text-foreground">{member.name}</h2>
            <p className="text-sm text-muted-foreground">{member.email}</p>
            <p className="text-sm text-muted-foreground mt-1">
              Last attendance: {member.last_attendance || 'Never'}
            </p>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-3 gap-3">
        <div className="bg-card rounded-xl p-4 text-center">
          <Activity className="h-6 w-6 text-primary mx-auto mb-2" />
          <p className="text-2xl font-bold text-foreground">
            {progress?.statistics?.total_workouts || 0}
          </p>
          <p className="text-xs text-muted-foreground">Workouts</p>
        </div>
        <div className="bg-card rounded-xl p-4 text-center">
          <CheckCircle className="h-6 w-6 text-success mx-auto mb-2" />
          <p className="text-2xl font-bold text-foreground">
            {progress?.statistics?.completed || 0}
          </p>
          <p className="text-xs text-muted-foreground">Completed</p>
        </div>
        <div className="bg-card rounded-xl p-4 text-center">
          <Award className="h-6 w-6 text-warning mx-auto mb-2" />
          <p className="text-2xl font-bold text-foreground">
            {progress?.statistics?.completion_rate?.toFixed(0) || 0}%
          </p>
          <p className="text-xs text-muted-foreground">Rate</p>
        </div>
      </div>

      {/* Recent Workouts */}
      <div>
        <h3 className="text-lg font-semibold text-foreground mb-3">Recent Workouts</h3>
        <div className="space-y-3">
          {progress?.workouts && progress.workouts.length > 0 ? (
            progress.workouts.map((workout: any) => (
              <div key={workout.workout_id} className="bg-card rounded-xl p-4 shadow-sm">
                <div className="flex items-center justify-between mb-2">
                  <p className="font-medium text-foreground">
                    {workout.category_name} - {workout.subtype_name}
                  </p>
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    workout.status === 'completed'
                      ? 'bg-success/20 text-success'
                      : workout.status === 'in_progress'
                      ? 'bg-primary/20 text-primary'
                      : 'bg-warning/20 text-warning-foreground'
                  }`}>
                    {workout.status === 'in_progress' ? 'In Progress' : workout.status?.charAt(0).toUpperCase() + workout.status?.slice(1)}
                  </span>
                </div>
                <div className="flex items-center justify-between text-sm text-muted-foreground">
                  <div className="flex items-center gap-1">
                    <Calendar className="h-4 w-4" />
                    <span>
                      {new Date(workout.target_date).toLocaleDateString()}
                    </span>
                  </div>
                  <span>
                    {workout.exercises?.filter((ex: any) => ex.is_completed).length || 0}/{workout.exercises?.length || 0} exercises
                  </span>
                </div>
              </div>
            ))
          ) : (
            <div className="bg-card rounded-xl p-8 text-center">
              <Target className="h-10 w-10 text-muted-foreground mx-auto mb-2" />
              <p className="text-muted-foreground text-sm">No workouts assigned yet</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function TrainerAssign() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [members, setMembers] = useState<TrainerMember[]>([]);
  const [step, setStep] = useState(1);
  const [selectedMember, setSelectedMember] = useState<TrainerMember | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<Category | null>(null);
  const [selectedSubtype, setSelectedSubtype] = useState<any>(null);
  const [targetDate, setTargetDate] = useState(new Date().toISOString().split('T')[0]);
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(true);
  const [assigning, setAssigning] = useState(false);

  const normalizeMember = (member: Partial<TrainerMember>): TrainerMember => ({
    id: member.id || '',
    name: member.name || 'Member',
    email: member.email || '',
    phone_number: member.phone_number,
    last_attendance: member.last_attendance,
    total_workouts: member.total_workouts || 0,
    completed_workouts: member.completed_workouts || 0,
    is_active: member.is_active ?? true,
  });

  const handleMemberAdded = (member: TrainerMember) => {
    const normalizedMember = normalizeMember(member);

    setMembers((currentMembers) => {
      const withoutDuplicate = currentMembers.filter((existing) => existing.id !== normalizedMember.id);
      return [normalizedMember, ...withoutDuplicate];
    });

    setSelectedMember(normalizedMember);
    setSelectedCategory(null);
    setSelectedSubtype(null);
    setNotes('');
    setTargetDate(new Date().toISOString().split('T')[0]);
    setStep(2);
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [membersData, categoriesData] = await Promise.all([
          trainerService.getMyMembers(),
          trainerService.getWorkoutLibrary(),
        ]);
        setMembers(membersData.members || []);
        setCategories(categoriesData || []);
      } catch (error) {
        console.error('Failed to fetch data:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  const handleAssign = async () => {
    if (!selectedMember || !selectedCategory || !selectedSubtype) return;
    
    setAssigning(true);
    try {
      // Build request object with proper optional fields
      const requestData: any = {
        member_id: selectedMember.id,
        category_id: selectedCategory.id,
        subtype_id: selectedSubtype.id,
        target_date: targetDate,
      };

      // Only include trainer_notes if it has a value
      if (notes && notes.trim()) {
        requestData.trainer_notes = notes;
      }

      console.log('Sending workout assignment:', requestData);

      const response = await trainerService.assignWorkout(requestData);
      
      // Construct success message from response data
      const message = `✅ Workout assigned to ${response.member_name || selectedMember.name}\n${response.category_name} - ${response.subtype_name}`;
      toast.success(message);
      
      setStep(1);
      setSelectedMember(null);
      setSelectedCategory(null);
      setSelectedSubtype(null);
      setNotes('');
      setTargetDate(new Date().toISOString().split('T')[0]);
    } catch (error: any) {
      console.error('Assign workout error:', error);
      const message = error.response?.data?.detail || 'Failed to assign workout';
      toast.error(message);
    } finally {
      setAssigning(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="px-4 py-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-foreground">Assign Workout</h1>
        <AddMemberModal onMemberAdded={handleMemberAdded} />
      </div>

      {/* Stepper */}
      <div className="flex items-center gap-2">
        {[1, 2, 3, 4].map((s) => (
          <div key={s} className="flex items-center flex-1">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                step >= s
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-muted text-muted-foreground'
              }`}
            >
              {s}
            </div>
            {s < 4 && (
              <div
                className={`flex-1 h-1 mx-2 rounded ${
                  step > s ? 'bg-primary' : 'bg-muted'
                }`}
              />
            )}
          </div>
        ))}
      </div>

      {step === 1 && (
        <div className="space-y-4">
          <p className="text-muted-foreground">Select a member</p>
          {members.length > 0 ? (
            members.map((member) => (
              <button
                key={member.id}
                onClick={() => {
                  setSelectedMember(member);
                  setStep(2);
                }}
                className="w-full bg-card rounded-xl p-4 flex items-center gap-3 shadow-sm hover:shadow-md transition-shadow"
              >
                <Avatar
                  src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${member.name}`}
                  name={member.name}
                  size="md"
                />
                <div className="text-left flex-1">
                  <p className="font-medium text-foreground">{member.name}</p>
                  <p className="text-sm text-muted-foreground">{member.email}</p>
                </div>
                <ChevronRight className="h-5 w-5 text-muted-foreground" />
              </button>
            ))
          ) : (
            <div className="bg-card rounded-2xl p-8 text-center shadow-sm">
              <Users className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
              <p className="font-medium text-foreground">No members assigned yet</p>
              <p className="text-sm text-muted-foreground mt-1">
                Add a member to start assigning workouts immediately.
              </p>
            </div>
          )}
        </div>
      )}

      {step === 2 && (
        <div className="space-y-4">
          <p className="text-muted-foreground">Choose a category</p>
          <div className="grid grid-cols-2 gap-3">
            {categories.map((cat) => (
              <button
                key={cat.id}
                onClick={() => {
                  setSelectedCategory(cat);
                  setStep(3);
                }}
                className="bg-card rounded-xl p-4 text-center shadow-sm hover:shadow-md transition-shadow"
              >
                <Dumbbell className="h-8 w-8 text-primary mx-auto mb-2" />
                <p className="font-medium text-foreground">{cat.name}</p>
              </button>
            ))}
          </div>
        </div>
      )}

      {step === 3 && selectedCategory && (
        <div className="space-y-4">
          <p className="text-muted-foreground">Choose a subtype</p>
          <div className="space-y-2">
            {selectedCategory.subtypes?.map((subtype) => (
              <button
                key={subtype.id}
                onClick={() => {
                  setSelectedSubtype(subtype);
                  setStep(4);
                }}
                className="w-full bg-card rounded-xl p-4 text-left shadow-sm hover:shadow-md transition-shadow flex items-center justify-between"
              >
                <span className="font-medium text-foreground">{subtype.name}</span>
                <ChevronRight className="h-5 w-5 text-muted-foreground" />
              </button>
            )) || (
              <p className="text-center text-muted-foreground">No subtypes available</p>
            )}
          </div>
        </div>
      )}

      {step === 4 && (
        <div className="space-y-4">
          <p className="text-muted-foreground">Confirm assignment</p>
          <div className="bg-card rounded-xl p-5 shadow-md space-y-4">
            <div className="flex items-center gap-3">
              <Avatar
                src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${selectedMember?.name}`}
                name={selectedMember?.name || ''}
                size="md"
              />
              <div>
                <p className="font-medium text-foreground">{selectedMember?.name}</p>
                <p className="text-sm text-muted-foreground">
                  {selectedCategory?.name} - {selectedSubtype?.name}
                </p>
              </div>
            </div>
            
            <div>
              <label className="text-sm font-medium text-foreground">Target Date</label>
              <input
                type="date"
                value={targetDate}
                onChange={(e) => setTargetDate(e.target.value)}
                className="w-full mt-1 p-3 rounded-xl bg-muted border-0 focus:ring-2 focus:ring-primary"
              />
            </div>

            <div>
              <label className="text-sm font-medium text-foreground">Notes (optional)</label>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Add any notes for the member..."
                className="w-full mt-1 p-3 rounded-xl bg-muted border-0 focus:ring-2 focus:ring-primary resize-none h-20"
              />
            </div>

            <Button
              onClick={handleAssign}
              disabled={assigning}
              className="w-full h-12 rounded-xl bg-primary text-primary-foreground font-semibold"
            >
              {assigning ? (
                <>
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Assigning...
                </>
              ) : (
                'Confirm Assignment'
              )}
            </Button>
          </div>
        </div>
      )}

      {step > 1 && (
        <Button
          variant="outline"
          onClick={() => setStep(step - 1)}
          className="w-full"
        >
          Back
        </Button>
      )}
    </div>
  );
}

function TrainerAssignments() {
  const [assignments, setAssignments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('');

  useEffect(() => {
    const fetchAssignments = async () => {
      try {
        const response = await trainerService.getMyAssignments(
          filter ? { status: filter } : undefined
        );
        setAssignments(response.assignments || []);
      } catch (error) {
        console.error('Failed to fetch assignments:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchAssignments();
  }, [filter]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="px-4 py-6 space-y-4">
      <h1 className="text-2xl font-bold text-foreground">Assignments</h1>
      <div className="flex gap-2 overflow-x-auto no-scrollbar pb-2">
        {['', 'assigned', 'in_progress', 'completed'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors ${
              filter === f
                ? 'bg-primary text-primary-foreground'
                : 'bg-card text-muted-foreground hover:bg-muted'
            }`}
          >
            {f === '' ? 'All' : f === 'in_progress' ? 'In Progress' : f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>
      <div className="space-y-3">
        {assignments.length > 0 ? (
          assignments.map((assignment) => (
            <div key={assignment.workout_id} className="bg-card rounded-xl p-4 shadow-sm">
              <div className="flex items-center gap-3 mb-3">
                <Avatar
                  src={`https://api.dicebear.com/7.x/avataaars/svg?seed=${assignment.member_name}`}
                  name={assignment.member_name}
                  size="md"
                />
                <div className="flex-1">
                  <p className="font-medium text-foreground">{assignment.member_name}</p>
                  <p className="text-sm text-muted-foreground">
                    {assignment.category} - {assignment.subtype}
                  </p>
                </div>
                <span className={`text-xs px-2 py-1 rounded-full ${
                  assignment.status === 'completed'
                    ? 'bg-success/20 text-success'
                    : assignment.status === 'in_progress'
                    ? 'bg-primary/20 text-primary'
                    : 'bg-warning/20 text-warning-foreground'
                }`}>
                  {assignment.status === 'in_progress' ? 'In Progress' : assignment.status}
                </span>
              </div>
              <div className="flex items-center justify-between text-sm text-muted-foreground">
                <div className="flex items-center gap-1">
                  <Calendar className="h-4 w-4" />
                  <span>
                    {new Date(assignment.target_date).toLocaleDateString()}
                  </span>
                </div>
                <span>
                  {assignment.completed_exercises}/{assignment.exercise_count} exercises
                </span>
              </div>
            </div>
          ))
        ) : (
          <div className="bg-card rounded-2xl p-8 text-center">
            <ClipboardList className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
            <p className="text-muted-foreground">No assignments found</p>
          </div>
        )}
      </div>
    </div>
  );
}

function TrainerSettings() {
  const { user, logout } = useAuth();
  const [showEditProfile, setShowEditProfile] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);

  const handleEditProfileSuccess = () => {
    setShowEditProfile(false);
  };

  return (
    <>
      <NotificationsModal
        isOpen={showNotifications}
        onClose={() => setShowNotifications(false)}
      />
      <div className="px-4 py-6 space-y-6">
        <div className="flex flex-col items-center text-center">
          <Avatar src={user?.avatar} name={user?.name || 'User'} size="xl" />
          <h1 className="text-2xl font-bold text-foreground mt-4">{user?.name}</h1>
          <p className="text-muted-foreground">{user?.email}</p>
          <span className="mt-2 px-3 py-1 rounded-full bg-primary/10 text-primary text-sm font-medium">
            Trainer
          </span>
        </div>

      <div className="space-y-3">
        {[
          { label: 'Edit Profile', icon: User, action: 'edit' },
          { label: 'Notifications', icon: Bell, action: 'notifications' },
        ].map((item) => (
          <button
            key={item.label}
            onClick={() => {
              console.log(`Trainer button clicked: ${item.label}`);
              if (item.action === 'edit') setShowEditProfile(true);
              if (item.action === 'notifications') setShowNotifications(true);
            }}
            className="w-full bg-card rounded-xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow"
          >
            <div className="flex items-center gap-3">
              <item.icon className="h-5 w-5 text-muted-foreground" />
              <span className="font-medium text-foreground">{item.label}</span>
            </div>
            <ChevronRight className="h-5 w-5 text-muted-foreground" />
          </button>
        ))}
      </div>

      {/* Edit Profile Dialog */}
      {showEditProfile && (
        <TrainerEditProfile
          onClose={() => setShowEditProfile(false)}
          onSuccess={handleEditProfileSuccess}
        />
      )}
      </div>
    </>
  );
}

export default function TrainerPanel() {
  const [showNotifications, setShowNotifications] = useState(false);

  return (
    <>
      <NotificationsModal
        isOpen={showNotifications}
        onClose={() => setShowNotifications(false)}
      />
      <div className="flex flex-col h-screen">
        <RoleBasedNavigation />
        <div className="flex-1 overflow-auto">
          <Routes>
            <Route index element={<TrainerDashboard />} />
            <Route path="members" element={<TrainerMembers />} />
            <Route path="assign" element={<TrainerAssign />} />
            <Route path="assignments" element={<TrainerAssignments />} />
            <Route path="settings" element={<TrainerSettings />} />
            <Route path="profile" element={<TrainerProfilePage />} />
            <Route path="*" element={<Navigate to="/trainer" replace />} />
          </Routes>
        </div>
      </div>
    </>
  );
}
