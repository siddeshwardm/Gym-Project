import React, { useEffect, useState, useRef } from 'react';
import { Routes, Route, Navigate, Link, useParams } from 'react-router-dom';
import { MobileLayout } from '@/components/mobile/MobileLayout';
import { BottomNav } from '@/components/mobile/BottomNav';
import { RoleBasedNavigation } from '@/components/RoleBasedNavigation';
import { MemberEditProfile } from '@/components/member/MemberEditProfile';
import { MembershipPlans } from '@/components/member/MembershipPlans';
import { NotificationsModal } from '@/components/Notifications';
import { useAuth } from '@/contexts/AuthContext';
import { Avatar } from '@/components/mobile/Avatar';
import { StatCard } from '@/components/mobile/StatCard';
import { CircularProgress } from '@/components/mobile/CircularProgress';
import { WorkoutCard } from '@/components/mobile/WorkoutCard';
import { StatusBadge } from '@/components/mobile/StatusBadge';
import { Button } from '@/components/ui/button';
import { memberService, type MemberDashboardResponse } from '@/api/memberService';
import { attendanceService } from '@/api/attendanceService';
import { toast } from 'sonner';
import {
  Home,
  ClipboardList,
  Search,
  QrCode,
  User,
  Flame,
  Calendar,
  Dumbbell,
  TrendingUp,
  Bell,
  ChevronRight,
  Crown,
  Loader2,
  CheckCircle,
  Camera,
  X,
  Edit2,
  Save,
  Heart,
  Activity,
  Phone,
  ArrowLeft,
  Plus,
  Minus,
  Check,
} from 'lucide-react';
import type { MemberWorkout, Category } from '@/types/gym';
import { Html5QrcodeScanner, Html5Qrcode } from 'html5-qrcode';

const navItems = [
  { icon: Home, label: 'Home', path: '/member' },
  { icon: ClipboardList, label: 'Workouts', path: '/member/workouts' },
  { icon: Search, label: 'Library', path: '/member/library' },
  { icon: QrCode, label: 'Check-In', path: '/member/checkin' },
  { icon: User, label: 'Profile', path: '/member/profile' },
];

function MemberDashboard() {
  const { user } = useAuth();
  const [dashboard, setDashboard] = useState<MemberDashboardResponse | null>(null);
  const [activeWorkouts, setActiveWorkouts] = useState<MemberWorkout[]>([]);
  const [loading, setLoading] = useState(true);
  const [showNotifications, setShowNotifications] = useState(false);

  console.log('MemberDashboard rendering, showNotifications:', showNotifications);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [dashboardData, workoutData] = await Promise.all([
          memberService.getDashboard(),
          memberService.getMyWorkouts().catch(() => ({ workouts: [] })),
        ]);
        setDashboard(dashboardData);
        // Filter for workouts that are assigned or currently in progress
        const filtered = (workoutData?.workouts || []).filter(
          (w: MemberWorkout) => w.status === 'assigned' || w.status === 'in_progress'
        );
        setActiveWorkouts(filtered);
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
    <>
      <NotificationsModal
        isOpen={showNotifications}
        onClose={() => setShowNotifications(false)}
      />
      <div className="px-4 py-6 space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <p className="text-muted-foreground text-sm">Welcome back,</p>
            <h1 className="text-2xl font-bold text-foreground">
              {dashboard?.member_name?.split(' ')[0] || user?.name?.split(' ')[0]} 💪
            </h1>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/member/checkin">
              <button className="p-2 rounded-full bg-card shadow-sm hover:shadow-md transition-shadow cursor-pointer text-primary">
                <QrCode className="h-5 w-5" />
              </button>
            </Link>
            <button
              onClick={() => {
                console.log('Notification button clicked!');
                setShowNotifications(true);
              }}
              className="relative p-2 rounded-full bg-card shadow-sm hover:shadow-md transition-shadow cursor-pointer"
            >
              <Bell className="h-5 w-5 text-muted-foreground" />
              <span className="absolute top-1 right-1 w-2 h-2 bg-primary rounded-full" />
            </button>
            <Avatar src={user?.avatar} name={user?.name || 'User'} size="md" />
          </div>
        </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-3">
        <StatCard
          icon={Dumbbell}
          label="Total Workouts"
          value={dashboard?.total_workouts || 0}
          variant="primary"
        />
        <StatCard
          icon={TrendingUp}
          label="Completed"
          value={dashboard?.completed_workouts || 0}
          variant="success"
        />
        <StatCard
          icon={Flame}
          label="Current Streak"
          value={`${dashboard?.current_streak || 0} days`}
          variant="warning"
        />
        <StatCard
          icon={Calendar}
          label="Attendance"
          value={dashboard?.total_attendance || 0}
          variant="accent"
        />
      </div>

      {/* Membership Card */}
      {dashboard?.membership_status === 'active' && (
        <div className="bg-gradient-to-r from-secondary to-secondary/80 rounded-2xl p-5 text-secondary-foreground shadow-lg">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Crown className="h-8 w-8" />
              <div>
                <p className="text-sm opacity-80">Membership</p>
                <p className="text-xl font-bold capitalize">
                  {user?.membership_plan?.tier ? `${user.membership_plan.tier} Plan` : 'Active'}
                </p>
              </div>
            </div>
            <CircularProgress
              value={80}
              max={100}
              size="sm"
              variant="accent"
              showValue={false}
            />
          </div>
          {dashboard?.membership_valid_till && (
            <div className="mt-4 flex items-center justify-between text-sm">
              <span className="opacity-80">Valid Until</span>
              <span className="font-bold">
                {new Date(dashboard.membership_valid_till).toLocaleDateString()}
              </span>
            </div>
          )}
        </div>
      )}

      {/* Today's Workout */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold text-foreground">Your Workouts</h2>
          <Link to="/member/workouts">
            <button className="flex items-center gap-1 text-sm text-primary font-medium">
              View all
              <ChevronRight className="h-4 w-4" />
            </button>
          </Link>
        </div>
        {activeWorkouts.length > 0 ? (
          <div className="space-y-3">
            {activeWorkouts.map((workout) => (
              <Link key={workout.workout_id} to={`/member/workouts/${workout.workout_id}`}>
                <WorkoutCard workout={workout} />
              </Link>
            ))}
          </div>
        ) : (
          <div className="bg-card rounded-2xl p-6 text-center shadow-sm">
            <Dumbbell className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
            <p className="text-muted-foreground">No workout scheduled for today</p>
            <Link to="/member/library">
              <Button className="mt-4" variant="outline">
                Browse Library
              </Button>
            </Link>
          </div>
        )}
      </div>

      {/* Trainer Card */}
      {dashboard?.assigned_trainer && (
        <div className="bg-card rounded-2xl p-4 shadow-md">
          <h3 className="text-sm font-medium text-muted-foreground mb-3">Your Trainer</h3>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Avatar
                name={dashboard.assigned_trainer.name}
                size="lg"
                online
              />
              <div>
                <p className="font-semibold text-foreground">{dashboard.assigned_trainer.name}</p>
                <p className="text-sm text-muted-foreground">Personal Trainer</p>
              </div>
            </div>
            <Button variant="outline" size="sm" className="rounded-xl">
              Contact
            </Button>
          </div>
        </div>
      )}
      </div>
    </>
  );
}

function MemberWorkouts() {
  const [workouts, setWorkouts] = useState<MemberWorkout[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('all');

  useEffect(() => {
    const fetchWorkouts = async () => {
      try {
        const status = filter === 'all' ? undefined : filter;
        const response = await memberService.getMyWorkouts(status);
        setWorkouts(response.workouts || []);
      } catch (error) {
        console.error('Failed to fetch workouts:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchWorkouts();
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
      <h1 className="text-2xl font-bold text-foreground">My Workouts</h1>
      <div className="flex gap-2 overflow-x-auto no-scrollbar pb-2">
        {['all', 'assigned', 'in_progress', 'completed'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors ${
              filter === f
                ? 'bg-primary text-primary-foreground'
                : 'bg-card text-muted-foreground hover:bg-muted'
            }`}
          >
            {f === 'all' ? 'All' : f === 'in_progress' ? 'In Progress' : f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>
      <div className="space-y-3">
        {workouts.length > 0 ? (
          workouts.map((workout) => (
            <Link key={workout.workout_id} to={`/member/workouts/${workout.workout_id}`}>
              <WorkoutCard workout={workout} />
            </Link>
          ))
        ) : (
          <div className="bg-card rounded-2xl p-8 text-center">
            <ClipboardList className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
            <p className="text-muted-foreground">No workouts found</p>
          </div>
        )}
      </div>
    </div>
  );
}

function MemberLibrary() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<Category | null>(null);
  const [selectedSubtype, setSelectedSubtype] = useState<any>(null);
  const [showAssignDialog, setShowAssignDialog] = useState(false);
  const [assignData, setAssignData] = useState<{ categoryId: string; subtypeId: string; categoryName: string; subtypeName: string } | null>(null);
  const [assigning, setAssigning] = useState(false);
  const [targetDate, setTargetDate] = useState('');

  useEffect(() => {
    const fetchLibrary = async () => {
      try {
        const data = await memberService.getWorkoutLibrary();
        setCategories(data || []);
        // Set default target date to tomorrow
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);
        setTargetDate(tomorrow.toISOString().split('T')[0]);
      } catch (error) {
        console.error('Failed to fetch library:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchLibrary();
  }, []);

  const handleSelfAssign = async () => {
    if (!assignData) return;
    setAssigning(true);
    try {
      await memberService.selfAssignWorkout({
        category_id: assignData.categoryId,
        subtype_id: assignData.subtypeId,
        target_date: targetDate,
      });
      toast.success('Workout assigned successfully!');
      setShowAssignDialog(false);
      setAssignData(null);
      setSelectedCategory(null);
      setSelectedSubtype(null);
    } catch (error: any) {
      console.error('Failed to assign workout:', error);
      toast.error(error.response?.data?.detail || 'Failed to assign workout');
    } finally {
      setAssigning(false);
    }
  };

  const openAssignDialog = (categoryId: string, subtypeId: string, categoryName: string, subtypeName: string) => {
    setAssignData({ categoryId, subtypeId, categoryName, subtypeName });
    setShowAssignDialog(true);
  };

  // Search functionality
  const getFilteredData = () => {
    if (!searchQuery) return categories;

    return categories.map(cat => ({
      ...cat,
      subtypes: cat.subtypes?.filter(sub =>
        sub.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        sub.exercises?.some((ex: any) => ex.name.toLowerCase().includes(searchQuery.toLowerCase()))
      ),
    })).filter(cat => cat.subtypes && cat.subtypes.length > 0);
  };

  const filteredCategories = getFilteredData();

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  const colors = ['bg-primary/10', 'bg-secondary/10', 'bg-accent/20', 'bg-success/10', 'bg-warning/10'];

  // Category Detail View
  if (selectedSubtype) {
    return (
      <div className="px-4 py-6 space-y-4">
        <div className="flex items-center gap-3">
          <button onClick={() => setSelectedSubtype(null)} className="p-2">
            <ArrowLeft className="h-5 w-5" />
          </button>
          <div>
            <p className="text-sm text-muted-foreground">{selectedCategory?.name}</p>
            <h1 className="text-2xl font-bold text-foreground">{selectedSubtype.name}</h1>
          </div>
        </div>

        <div className="space-y-3">
          {selectedSubtype.exercises && selectedSubtype.exercises.length > 0 ? (
            selectedSubtype.exercises.map((exercise: any) => (
              <div key={exercise.id} className="bg-card rounded-xl p-4 shadow-sm">
                <h3 className="font-semibold text-foreground mb-1">{exercise.name}</h3>
                {exercise.description && (
                  <p className="text-sm text-muted-foreground mb-2">{exercise.description}</p>
                )}
                <div className="flex items-center gap-4 text-sm text-muted-foreground">
                  <span>{exercise.default_sets} sets</span>
                  <span>×</span>
                  <span>{exercise.default_reps} reps</span>
                </div>
              </div>
            ))
          ) : (
            <p className="text-center text-muted-foreground">No exercises in this workout</p>
          )}
        </div>

        <Button
          onClick={() => openAssignDialog(
            selectedCategory!.id,
            selectedSubtype.id,
            selectedCategory!.name,
            selectedSubtype.name
          )}
          className="w-full h-12 rounded-xl bg-primary text-primary-foreground font-semibold sticky bottom-4"
        >
          Assign to Me
        </Button>
      </div>
    );
  }

  // Subtype List View
  if (selectedCategory) {
    return (
      <div className="px-4 py-6 space-y-4">
        <div className="flex items-center gap-3">
          <button onClick={() => setSelectedCategory(null)} className="p-2">
            <ArrowLeft className="h-5 w-5" />
          </button>
          <h1 className="text-2xl font-bold text-foreground">{selectedCategory.name}</h1>
        </div>

        <div className="space-y-3">
          {selectedCategory.subtypes && selectedCategory.subtypes.length > 0 ? (
            selectedCategory.subtypes.map((subtype) => (
              <div
                key={subtype.id}
                className="bg-card rounded-xl p-4 shadow-sm"
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1" onClick={() => setSelectedSubtype(subtype)}>
                    <h3 className="font-semibold text-foreground mb-1">{subtype.name}</h3>
                    <p className="text-sm text-muted-foreground">
                      {subtype.exercises?.length || 0} exercises
                    </p>
                  </div>
                  <button
                    onClick={() => openAssignDialog(
                      selectedCategory.id,
                      subtype.id,
                      selectedCategory.name,
                      subtype.name
                    )}
                    className="ml-4 px-4 py-2 bg-primary text-primary-foreground rounded-lg text-sm font-medium"
                  >
                    Assign
                  </button>
                </div>
              </div>
            ))
          ) : (
            <p className="text-center text-muted-foreground">No subtypes available</p>
          )}
        </div>
      </div>
    );
  }

  // Main Library View
  return (
    <div className="px-4 py-6 space-y-6">
      <h1 className="text-2xl font-bold text-foreground">Workout Library</h1>

      {/* Search Bar */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-muted-foreground" />
        <input
          type="text"
          placeholder="Search exercises..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full pl-10 pr-4 py-3 border border-border rounded-xl bg-background focus:outline-none focus:ring-2 focus:ring-primary"
        />
        {searchQuery && (
          <button
            onClick={() => setSearchQuery('')}
            className="absolute right-3 top-1/2 transform -translate-y-1/2"
          >
            <X className="h-5 w-5 text-muted-foreground" />
          </button>
        )}
      </div>

      {/* Categories Grid */}
      <div className="grid grid-cols-2 gap-3">
        {filteredCategories.length > 0 ? (
          filteredCategories.map((cat, i) => (
            <button
              key={cat.id}
              onClick={() => setSelectedCategory(cat)}
              className={`${colors[i % colors.length]} rounded-2xl p-5 text-left transition-all hover:shadow-md active:scale-[0.98]`}
            >
              <Dumbbell className="h-8 w-8 text-foreground/70 mb-3" />
              <h3 className="font-semibold text-foreground">{cat.name}</h3>
              <p className="text-sm text-muted-foreground">
                {cat.subtypes?.length || 0} variations
              </p>
            </button>
          ))
        ) : (
          <div className="col-span-2 bg-card rounded-2xl p-8 text-center">
            <p className="text-muted-foreground">
              {searchQuery ? 'No results found' : 'No categories available'}
            </p>
          </div>
        )}
      </div>

      {/* Assignment Dialog */}
      {showAssignDialog && assignData && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-background rounded-2xl p-6 max-w-md w-full shadow-xl">
            <h2 className="text-xl font-bold text-foreground mb-4">Assign Workout</h2>

            <div className="space-y-4 mb-6">
              <div>
                <p className="text-sm text-muted-foreground">Category</p>
                <p className="font-semibold text-foreground">{assignData.categoryName}</p>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Workout Type</p>
                <p className="font-semibold text-foreground">{assignData.subtypeName}</p>
              </div>
              <div>
                <label className="text-sm text-muted-foreground">Target Date</label>
                <input
                  type="date"
                  value={targetDate}
                  onChange={(e) => setTargetDate(e.target.value)}
                  min={new Date().toISOString().split('T')[0]}
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                />
              </div>
            </div>

            <div className="flex gap-3">
              <Button
                onClick={() => {
                  setShowAssignDialog(false);
                  setAssignData(null);
                }}
                variant="outline"
                className="flex-1"
                disabled={assigning}
              >
                Cancel
              </Button>
              <Button
                onClick={handleSelfAssign}
                className="flex-1"
                disabled={assigning}
              >
                {assigning ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Assigning...
                  </>
                ) : (
                  'Confirm'
                )}
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export function MemberCheckIn() {
  const [checking, setChecking] = useState(false);
  const [checkedIn, setCheckedIn] = useState(false);
  const [streak, setStreak] = useState(0);
  const [showScanner, setShowScanner] = useState(false);
  const [showManualEntry, setShowManualEntry] = useState(false);
  const [memberId, setMemberId] = useState('');
  const [cameraError, setCameraError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    let scanner: Html5QrcodeScanner | null = null;
    if (showScanner && !cameraError) {
      scanner = new Html5QrcodeScanner(
        'qr-reader',
        { fps: 10, qrbox: { width: 250, height: 250 } },
        /* verbose= */ false
      );
      scanner.render(
        (decodedText) => {
          scanner?.clear();
          handleCheckIn(decodedText);
        },
        (error) => {
          // Scanning
        }
      );
    }
    return () => {
      scanner?.clear().catch(console.error);
    };
  }, [showScanner, cameraError]);

  const handleCheckIn = async (qrToken?: string) => {
    setChecking(true);
    try {
      // If we have a QR token, send it to the scan-qr endpoint
      // Otherwise, perform a standard check-in
      const response = qrToken 
        ? await attendanceService.scanQRCheckIn(qrToken)
        : await attendanceService.checkIn();
        
      setCheckedIn(true);
      setStreak(response.streak || 0);
      setShowScanner(false);
      setShowManualEntry(false);
      toast.success(response.message || 'Successfully checked in!');
    } catch (error: any) {
      const message = error.response?.data?.detail || error.message || 'Check-in failed. Please try again.';
      toast.error(message);
      console.error('Check-in error:', error);
    } finally {
      setChecking(false);
    }
  };

  const handleManualCheckIn = () => {
    if (!memberId.trim()) {
      toast.error('Please enter your Member ID');
      return;
    }
    handleCheckIn(memberId);
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    // Basic check: Is this file very old?
    const fileAgeMinutes = (new Date().getTime() - file.lastModified) / (1000 * 60);
    if (fileAgeMinutes > 10) {
      toast.warning("Old File Detected", {
        description: "You are uploading a file from over 10 minutes ago. It might be invalid."
      });
    }

    setChecking(true);
    
    // Ensure a stable container for the scanner instance
    let tempDiv = document.getElementById('file-scan-temp');
    if (!tempDiv) {
      tempDiv = document.createElement('div');
      tempDiv.id = 'file-scan-temp';
      tempDiv.style.display = 'none';
      document.body.appendChild(tempDiv);
    }

    // Create scanner with better resolution settings
    const html5QrCode = new Html5Qrcode("file-scan-temp", {
      verbose: false,
    });

    try {
      // Use scanFile with image preprocessing enabled (true as second argument)
      const result = await html5QrCode.scanFileV2(file, true);
      await handleCheckIn(result.decodedText);
    } catch (err) {
      console.warn("QR Scan Engine Error:", err);
      toasterror("Scan Failed", {
        description: "Could not find a valid QR code. Please ensure the image is clear and has a white background."
      });
      setChecking(false);
    } finally {
      // Ensure the instance is cleaned up to prevent memory leaks or state issues
      html5QrCode.clear();
    }
  };

  const handleError = (err: any) => {
    console.error('Camera error:', err);
    setCameraError('Failed to access camera. Please check permissions.');
    toast.error('Camera access denied or not available');
  };

  const openScanner = () => {
    setCameraError(null);
    setShowScanner(true);
    setShowManualEntry(false);
  };

  const closeScanner = () => {
    setShowScanner(false);
    setCameraError(null);
  };

  const openManualEntry = () => {
    setShowManualEntry(true);
    setShowScanner(false);
    setMemberId('');
  };

  const closeManualEntry = () => {
    setShowManualEntry(false);
    setMemberId('');
  };

  return (
    <div className="px-4 py-6 flex flex-col items-center justify-center min-h-[70vh]">
      <div className="bg-card rounded-3xl p-8 shadow-xl text-center max-w-md w-full">
        {checkedIn ? (
          <>
            <div className="w-24 h-24 bg-success/20 rounded-full flex items-center justify-center mx-auto mb-6">
              <CheckCircle className="h-12 w-12 text-success" />
            </div>
            <h2 className="text-xl font-bold text-foreground mb-2">Checked In!</h2>
            <p className="text-muted-foreground mb-4">
              Current streak: <span className="font-bold text-primary">{streak} days</span>
            </p>
            <Button
              onClick={() => {
                setCheckedIn(false);
                setStreak(0);
              }}
              variant="outline"
              className="mt-4"
            >
              Done
            </Button>
          </>
        ) : showScanner ? (
          <>
            <div className="relative mb-6">
              <button
                onClick={closeScanner}
                className="absolute top-2 right-2 z-10 p-2 bg-background/80 rounded-full shadow-lg hover:bg-background"
              >
                <X className="h-5 w-5 text-foreground" />
              </button>
              <div className="w-full bg-black rounded-2xl overflow-hidden min-h-[300px]">
                {cameraError ? (
                  <div className="flex items-center justify-center h-full text-white p-4">
                    <p className="text-center">{cameraError}</p>
                  </div>
                ) : (
                  <div id="qr-reader" className="w-full"></div>
                )}
              </div>
            </div>
            <h2 className="text-xl font-bold text-foreground mb-2">Scan QR Code</h2>
            <p className="text-muted-foreground mb-6">
              Point your camera at the gym's QR code
            </p>
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              accept="image/*" 
              onChange={handleFileUpload} 
            />
            <Button 
              variant="outline" 
              className="w-full mb-4" 
              onClick={() => fileInputRef.current?.click()}
            >
              Upload QR Image instead
            </Button>
            {checking && (
              <div className="flex items-center justify-center gap-2 text-primary">
                <Loader2 className="h-5 w-5 animate-spin" />
                <span>Processing check-in...</span>
              </div>
            )}
          </>
        ) : showManualEntry ? (
          <>
            <div className="flex items-center justify-between mb-6">
              <button
                onClick={closeManualEntry}
                className="p-2 rounded-lg hover:bg-muted -ml-2"
              >
                <ArrowLeft className="h-5 w-5 text-foreground" />
              </button>
              <h2 className="text-xl font-bold text-foreground flex-1">Manual Check-In</h2>
              <div className="w-10"></div>
            </div>
            <p className="text-muted-foreground mb-6">
              Enter your Member ID to check in
            </p>
            <div className="space-y-4">
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
                <input
                  type="text"
                  value={memberId}
                  onChange={(e) => setMemberId(e.target.value)}
                  placeholder="Member ID"
                  className="w-full h-12 pl-10 pr-4 rounded-xl bg-muted border-0 focus:ring-2 focus:ring-primary text-foreground placeholder:text-muted-foreground"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter' && !checking) {
                      handleManualCheckIn();
                    }
                  }}
                  disabled={checking}
                />
              </div>
              <Button
                onClick={handleManualCheckIn}
                disabled={checking || !memberId.trim()}
                className="w-full h-12 rounded-xl bg-primary text-primary-foreground font-semibold"
              >
                {checking ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    Checking in...
                  </>
                ) : (
                  <>
                    <CheckCircle className="h-5 w-5 mr-2" />
                    Check In
                  </>
                )}
              </Button>
            </div>
          </>
        ) : (
          <>
            <div className="w-48 h-48 bg-muted rounded-2xl flex items-center justify-center mx-auto mb-6">
              <QrCode className="h-24 w-24 text-muted-foreground" />
            </div>
            <h2 className="text-xl font-bold text-foreground mb-2">Ready to Check In?</h2>
            <p className="text-muted-foreground mb-6">
              Choose your preferred check-in method
            </p>
            <div className="space-y-3">
              <Button
                onClick={openScanner}
                className="w-full h-12 rounded-xl bg-primary text-primary-foreground font-semibold"
              >
                <Camera className="h-5 w-5 mr-2" />
                Scan QR Code
              </Button>
              <Button
                onClick={openManualEntry}
                variant="outline"
                className="w-full h-12 rounded-xl font-semibold"
              >
                <User className="h-5 w-5 mr-2" />
                Enter Member ID
              </Button>
              <Button
                onClick={() => handleCheckIn()}
                disabled={checking}
                variant="outline"
                className="w-full h-12 rounded-xl font-semibold"
              >
                {checking ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    Checking in...
                  </>
                ) : (
                  <>
                    <CheckCircle className="h-5 w-5 mr-2" />
                    Quick Check In
                  </>
                )}
              </Button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function TodaysWorkout() {
  const [workout, setWorkout] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [expandedExercise, setExpandedExercise] = useState<string | null>(null);

  useEffect(() => {
    const fetchWorkout = async () => {
      try {
        const data = await memberService.getTodayWorkout();
        const workouts = (data as any)?.workouts || [];
        const chosen =
          workouts.find((w: any) => w.status !== 'completed') ||
          workouts[0] ||
          null;
        setWorkout(chosen);
      } catch (error) {
        console.error('Failed to fetch today\'s workout:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchWorkout();
  }, []);

  const logSet = async (exerciseId: string, reps: number[], weight: number) => {
    if (!workout) return;
    try {
      await memberService.logExerciseSet(workout.workout_id, exerciseId, {
        actual_reps: reps,
        actual_weight: weight,
      });
      // Mark as in progress on first activity (unless already completed)
      const current = workout.exercises?.find((ex: any) => ex.exercise_id === exerciseId);
      if (current && !current.is_completed && (current.status === 'not_started' || !current.status)) {
        await memberService.updateExerciseStatus(workout.workout_id, exerciseId, { status: 'in_progress' });
      }
      toast.success('Sets logged successfully');
      // Refresh workout
      const updated = await memberService.getWorkoutDetails(workout.workout_id);
      setWorkout(updated);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to log sets');
    }
  };

  const updateExerciseStatus = async (exerciseId: string, status: 'not_started' | 'in_progress' | 'completed') => {
    if (!workout) return;
    try {
      await memberService.updateExerciseStatus(workout.workout_id, exerciseId, { status });
      const updated = await memberService.getWorkoutDetails(workout.workout_id);
      setWorkout(updated);
      toast.success('Status updated');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to update status');
    }
  };

  const completeWorkout = async (feedback: string) => {
    if (!workout) return;
    try {
      await memberService.completeWorkout(workout.workout_id, { member_feedback: feedback });
      toast.success('Workout completed!');
      const updated = await memberService.getWorkoutDetails(workout.workout_id);
      setWorkout(updated);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to complete workout');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!workout) {
    return (
      <div className="px-4 py-6 flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <Dumbbell className="h-16 w-16 text-muted-foreground mx-auto mb-4" />
          <h2 className="text-xl font-bold text-foreground mb-2">No Workout Today</h2>
          <p className="text-muted-foreground">You don't have a scheduled workout for today</p>
        </div>
      </div>
    );
  }

  const completedCount = workout.exercises?.filter((ex: any) => ex.is_completed).length || 0;
  const totalCount = workout.exercises?.length || 0;
  const progress = totalCount > 0 ? (completedCount / totalCount) * 100 : 0;

  return (
    <div className="px-4 py-6 space-y-4">
      {/* Header */}
      <div>
        <p className="text-sm text-muted-foreground">{workout.category_name}</p>
        <h1 className="text-2xl font-bold text-foreground">{workout.subtype_name}</h1>
        <p className="text-sm text-muted-foreground">
          Target: {new Date(workout.target_date).toLocaleDateString()}
        </p>
      </div>

      {/* Progress */}
      <div className="bg-card rounded-xl p-4 shadow-sm">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium">Progress</span>
          <span className="text-sm text-muted-foreground">{completedCount}/{totalCount} exercises</span>
        </div>
        <div className="w-full bg-muted rounded-full h-2">
          <div className="bg-primary h-2 rounded-full transition-all" style={{ width: `${progress}%` }} />
        </div>
      </div>

      {/* Trainer Notes */}
      {workout.trainer_notes && (
        <div className="bg-accent/10 border border-accent/20 rounded-xl p-4">
          <p className="text-sm font-medium text-foreground mb-1">Trainer Notes</p>
          <p className="text-sm text-muted-foreground">{workout.trainer_notes}</p>
        </div>
      )}

      {/* Exercises */}
      <div className="space-y-3">
        {workout.exercises?.map((exercise: any) => (
          <ExerciseCard
            key={exercise.exercise_id}
            exercise={exercise}
            workoutId={workout.workout_id}
            expanded={expandedExercise === exercise.exercise_id}
            onToggle={() => setExpandedExercise(expandedExercise === exercise.exercise_id ? null : exercise.exercise_id)}
            onLogSet={logSet}
            onUpdateStatus={updateExerciseStatus}
          />
        ))}
      </div>

      {/* Complete Workout Button */}
      {workout.status !== 'completed' && (
        <div className="space-y-3">
          <Button
            onClick={() => {
              completeWorkout(''); // Directly complete without prompt
            }}
            className="w-full h-12 rounded-xl bg-success text-white font-semibold hover:bg-success/90"
          >
            <Check className="h-5 w-5 mr-2" />
            {completedCount === totalCount ? 'Complete Workout' : `Complete Workout (${completedCount}/${totalCount})`}
          </Button>
          {completedCount < totalCount && (
            <p className="text-xs text-muted-foreground text-center">
              💡 Tip: Log your exercises first for better tracking, or complete without logging
            </p>
          )}
        </div>
      )}

      {workout.status === 'completed' && (
        <div className="bg-success/10 border border-success/20 rounded-xl p-4 text-center">
          <CheckCircle className="h-8 w-8 text-success mx-auto mb-2" />
          <p className="font-semibold text-success">Workout Completed!</p>
          {workout.member_feedback && (
            <p className="text-sm text-muted-foreground mt-2">{workout.member_feedback}</p>
          )}
        </div>
      )}
    </div>
  );
}

function ExerciseCard({ exercise, workoutId, expanded, onToggle, onLogSet, onUpdateStatus }: any) {
  const [sets, setSets] = useState<number[]>(() => Array(Number(exercise.default_sets) || 3).fill(Number(exercise.default_reps) || 10));
  const [weight, setWeight] = useState(exercise.last_weight || 0);
  const [logging, setLogging] = useState(false);

  const handleLog = async () => {
    setLogging(true);
    try {
      await onLogSet(exercise.exercise_id, sets, weight);
    } finally {
      setLogging(false);
    }
  };

  const currentStatus: 'not_started' | 'in_progress' | 'completed' =
    exercise.is_completed ? 'completed' : (exercise.status || 'not_started');

  return (
    <div className="bg-card rounded-xl shadow-sm overflow-hidden">
      <div className="p-4">
        <div className="flex items-center justify-between">
          <div className="flex-1" onClick={onToggle}>
            <h3 className="font-semibold text-foreground">{exercise.exercise_name}</h3>
            {exercise.description && (
              <p className="text-sm text-muted-foreground">{exercise.description}</p>
            )}
            <p className="text-sm text-muted-foreground mt-1">
              {exercise.default_sets} sets × {exercise.default_reps} reps
            </p>
          </div>
          {exercise.is_completed && (
            <CheckCircle className="h-6 w-6 text-success ml-3" />
          )}
        </div>

        <div className="mt-3 flex items-center justify-between">
          <span className="text-xs text-muted-foreground">Status</span>
          <select
            value={currentStatus}
            onChange={(e) => onUpdateStatus?.(exercise.exercise_id, e.target.value)}
            className="h-9 px-3 rounded-lg border border-border bg-background text-sm"
            disabled={logging}
          >
            <option value="not_started">Not started</option>
            <option value="in_progress">In progress</option>
            <option value="completed">Completed</option>
          </select>
        </div>
      </div>

      {expanded && !exercise.is_completed && (
        <div className="border-t border-border p-4 space-y-4">
          <div>
            <label className="text-sm font-medium text-muted-foreground">Weight (kg)</label>
            <input
              type="number"
              value={weight || ''}
              onChange={(e) => setWeight(parseFloat(e.target.value) || 0)}
              className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
              placeholder="Enter weight"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-muted-foreground">Reps per Set</label>
            <div className="space-y-2 mt-2">
              {sets.map((reps, index) => (
                <div key={index} className="flex items-center gap-2">
                  <span className="text-sm text-muted-foreground w-12">Set {index + 1}</span>
                  <button
                    onClick={() => {
                      const newSets = [...sets];
                      newSets[index] = Math.max(0, newSets[index] - 1);
                      setSets(newSets);
                    }}
                    className="p-2 rounded-lg bg-muted hover:bg-muted/80"
                  >
                    <Minus className="h-4 w-4" />
                  </button>
                  <span className="text-lg font-semibold w-12 text-center">{reps}</span>
                  <button
                    onClick={() => {
                      const newSets = [...sets];
                      newSets[index] = newSets[index] + 1;
                      setSets(newSets);
                    }}
                    className="p-2 rounded-lg bg-muted hover:bg-muted/80"
                  >
                    <Plus className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          <Button
            onClick={handleLog}
            disabled={logging || weight === 0}
            className="w-full"
          >
            {logging ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Logging...
              </>
            ) : (
              'Log Sets'
            )}
          </Button>
        </div>
      )}

      {expanded && exercise.is_completed && exercise.completed_sets && (
        <div className="border-t border-border p-4">
          <p className="text-sm font-medium text-success mb-2">Completed Sets:</p>
          {exercise.completed_sets.map((set: any, index: number) => (
            <div key={index} className="text-sm text-muted-foreground">
              Set {set.set_number}: {set.reps} reps @ {set.weight}kg
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function WorkoutDetail() {
  const { id } = useParams<{ id: string }>();
  const [workout, setWorkout] = useState<MemberWorkout | null>(null);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState<string | null>(null);
  const [completing, setCompleting] = useState(false);

  const fetchWorkout = async () => {
    if (!id) return;
    try {
      const data = await memberService.getWorkoutDetails(id);
      setWorkout(data as MemberWorkout);
    } catch (error) {
      console.error('Failed to fetch workout:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWorkout();
  }, [id]);

  const toggleExerciseCompletion = async (exerciseId: string, currentCompleted: boolean) => {
    if (!workout || !id) return;
    setUpdating(exerciseId);
    try {
      await memberService.updateExerciseStatus(id, exerciseId, {
        is_completed: !currentCompleted,
        status: !currentCompleted ? 'completed' : 'not_started'
      });
      toast.success(currentCompleted ? 'Exercise reset' : 'Exercise completed! ✅');
      await fetchWorkout();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to update exercise');
    } finally {
      setUpdating(null);
    }
  };

  const handleCompleteWorkout = async () => {
    if (!workout || !id) return;
    setCompleting(true);
    try {
      // Directly complete without prompt, passing an empty string for feedback
      await memberService.completeWorkout(id, { member_feedback: '' });
      toast.success('Workout finished! Great job! 🎉');
      await fetchWorkout();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to complete workout');
    } finally {
      setCompleting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!workout) {
    return (
      <div className="px-4 py-6">
        <p className="text-center text-muted-foreground">Workout not found</p>
      </div>
    );
  }

  const completedCount = workout.exercises?.filter((ex: any) => ex.is_completed).length || 0;
  const totalCount = workout.exercises?.length || 0;

  return (
    <div className="px-4 py-6 space-y-4">
      <div className="flex items-center gap-3">
        <button onClick={() => window.history.back()} className="p-2">
          <ArrowLeft className="h-5 w-5" />
        </button>
        <div>
          <p className="text-sm text-muted-foreground">{workout.category_name}</p>
          <h1 className="text-2xl font-bold text-foreground">{workout.subtype_name}</h1>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <StatusBadge status={workout.status} />
        <span className="text-sm text-muted-foreground">
          {completedCount}/{totalCount} exercises completed
        </span>
      </div>

      {workout.trainer_notes && (
        <div className="bg-accent/10 border border-accent/20 rounded-xl p-4">
          <p className="text-sm font-medium text-foreground mb-1">Trainer Notes</p>
          <p className="text-sm text-muted-foreground">{workout.trainer_notes}</p>
        </div>
      )}

      <div className="space-y-3">
        {workout.exercises?.map((exercise: any) => (
          <div key={exercise.exercise_id} className="bg-card rounded-xl p-4 shadow-sm border border-transparent hover:border-primary/20 transition-all">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-foreground">{exercise.exercise_name}</h3>
                <p className="text-sm text-muted-foreground">
                  {exercise.default_sets} sets × {exercise.default_reps} reps
                </p>
              </div>
              <button
                onClick={() => toggleExerciseCompletion(exercise.exercise_id, !!exercise.is_completed)}
                disabled={updating === exercise.exercise_id}
                className={`p-2 rounded-full transition-all ${
                  exercise.is_completed 
                    ? 'bg-success/20 text-success' 
                    : 'bg-muted text-muted-foreground hover:bg-success/10 hover:text-success'
                }`}
              >
                {updating === exercise.exercise_id ? (
                  <Loader2 className="h-6 w-6 animate-spin" />
                ) : (
                  <CheckCircle className={`h-6 w-6 ${exercise.is_completed ? 'fill-success/20' : ''}`} />
                )}
              </button>
            </div>
          </div>
        ))}
      </div>

      {workout.status !== 'completed' && (
        <Button
          onClick={handleCompleteWorkout}
          disabled={completing}
          className="w-full h-12 rounded-xl bg-success text-white font-semibold hover:bg-success/90 mt-6"
        >
          {completing ? <Loader2 className="mr-2 h-5 w-5 animate-spin" /> : <Check className="mr-2 h-5 w-5" />}
          {completedCount === totalCount ? 'Finish Workout' : `Finish Workout (${completedCount}/${totalCount})`}
        </Button>
      )}
    </div>
  );
}

function MemberProfile() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState<'overview' | 'medical' | 'physical' | 'emergency'>('overview');
  const [editMode, setEditMode] = useState(false);
  const [showEditProfile, setShowEditProfile] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [profile, setProfile] = useState<any>(null);
  const [assignedTrainer, setAssignedTrainer] = useState<{ id: string; name: string } | null>(null);
  const [formData, setFormData] = useState({
    medical_profile: {
      medical_conditions: [] as string[],
      current_medications: '',
      allergies: '',
      injuries: [] as string[],
    },
    physical_profile: {
      height: 0,
      weight: 0,
      blood_group: '',
      date_of_birth: '',
      gender: '',
    },
    emergency_contact: {
      full_name: '',
      phone_number: '',
      relationship: '',
    },
  });

  const handleEditProfileSuccess = () => {
    setShowEditProfile(false);
  };

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const [data, dashboardData] = await Promise.all([
          memberService.getProfile(),
          memberService.getDashboard().catch(() => null),
        ]);
        setProfile(data);
        setAssignedTrainer(dashboardData?.assigned_trainer || null);
        setFormData({
          medical_profile: {
            medical_conditions: data.medical_profile?.medical_conditions || [],
            current_medications: data.medical_profile?.current_medications || '',
            allergies: data.medical_profile?.allergies || '',
            injuries: data.medical_profile?.injuries || [],
          },
          physical_profile: {
            height: data.physical_profile?.height || 0,
            weight: data.physical_profile?.weight || 0,
            blood_group: data.physical_profile?.blood_group || '',
            date_of_birth: data.physical_profile?.date_of_birth || '',
            gender: data.physical_profile?.gender || '',
          },
          emergency_contact: data.emergency_contact || {
            full_name: '',
            phone_number: '',
            relationship: '',
          },
        });
      } catch (error) {
        console.error('Failed to fetch profile:', error);
        toast.error('Failed to load profile');
      } finally {
        setLoading(false);
      }
    };
    fetchProfile();
  }, []);

  const handleSave = async () => {
    setSaving(true);
    try {
      const updated = await memberService.updateProfile(formData);
      setProfile(updated);
      setEditMode(false);
      toast.success('Profile updated successfully');
    } catch (error) {
      console.error('Failed to update profile:', error);
      toast.error('Failed to update profile');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  const tabs = [
    { id: 'overview', label: 'Overview', icon: User },
    { id: 'medical', label: 'Medical', icon: Heart },
    { id: 'physical', label: 'Physical', icon: Activity },
    { id: 'emergency', label: 'Emergency', icon: Phone },
  ];
  const profileAssignedTrainer =
    profile?.assigned_trainer && typeof profile.assigned_trainer === 'object'
      ? profile.assigned_trainer
      : assignedTrainer;

  return (
    <div className="px-4 py-6 space-y-6">
      {/* Profile Header */}
      <div className="flex flex-col items-center text-center">
        <Avatar src={user?.avatar} name={user?.name || 'User'} size="xl" />
        <h1 className="text-2xl font-bold text-foreground mt-4">{user?.name}</h1>
        <p className="text-muted-foreground">{user?.email}</p>
        {user?.phone_number && (
          <p className="text-sm text-muted-foreground">{user.phone_number}</p>
        )}
      </div>

      {/* Sign Out Button */}
      <div className="flex justify-center">
        <Button
          variant="outline"
          onClick={logout}
          className="w-24 h-10 rounded-xl border-destructive text-destructive hover:bg-destructive/10"
        >
          Sign Out
        </Button>
      </div>

      {/* Edit Profile Button */}
      <div className="flex justify-center">
        <Button
          onClick={() => setShowEditProfile(true)}
          className="flex items-center gap-2 h-10 rounded-xl bg-primary text-primary-foreground"
        >
          <User className="h-4 w-4" />
          Edit Profile
        </Button>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 overflow-x-auto no-scrollbar pb-2">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors flex items-center gap-2 ${
              activeTab === tab.id
                ? 'bg-primary text-primary-foreground'
                : 'bg-card text-muted-foreground hover:bg-muted'
            }`}
          >
            <tab.icon className="h-4 w-4" />
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="space-y-4">
        {activeTab === 'overview' && (
          <div className="space-y-3">
            {profileAssignedTrainer && (
              <div className="bg-card rounded-xl p-4 shadow-sm">
                <h3 className="text-sm font-medium text-muted-foreground mb-2">Assigned Trainer</h3>
                <div className="flex items-center gap-3">
                  <Avatar name={profileAssignedTrainer.name} size="md" />
                  <div>
                    <p className="font-semibold text-foreground">{profileAssignedTrainer.name}</p>
                    <p className="text-sm text-muted-foreground">Personal Trainer</p>
                  </div>
                </div>
              </div>
            )}
            {profile?.membership_plan && (
              <div className="bg-card rounded-xl p-4 shadow-sm">
                <h3 className="text-sm font-medium text-muted-foreground mb-2">Membership</h3>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-foreground capitalize">
                      {profile.membership_plan.tier} Plan
                    </p>
                    <p className="text-sm text-muted-foreground">
                      Valid till: {new Date(profile.membership_plan.valid_till).toLocaleDateString()}
                    </p>
                  </div>
                  <Crown className="h-8 w-8 text-primary" />
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'medical' && (
          <div className="bg-card rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-foreground">Medical Profile</h3>
              {!editMode ? (
                <Button onClick={() => setEditMode(true)} size="sm" variant="outline">
                  <Edit2 className="h-4 w-4 mr-2" />
                  Edit
                </Button>
              ) : (
                <div className="flex gap-2">
                  <Button onClick={() => setEditMode(false)} size="sm" variant="outline">
                    Cancel
                  </Button>
                  <Button onClick={handleSave} size="sm" disabled={saving}>
                    {saving ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Save className="h-4 w-4 mr-2" />}
                    Save
                  </Button>
                </div>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Medical Conditions</label>
              {editMode ? (
                <input
                  type="text"
                  value={(formData.medical_profile.medical_conditions || []).join(', ')}
                  onChange={(e) => setFormData({
                    ...formData,
                    medical_profile: {
                      ...formData.medical_profile,
                      medical_conditions: e.target.value.split(',').map(s => s.trim()).filter(Boolean),
                    }
                  })}
                  placeholder="e.g., Asthma, Diabetes (comma separated)"
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                />
              ) : (
                <p className="text-foreground mt-1">
                  {formData.medical_profile.medical_conditions?.length > 0
                    ? formData.medical_profile.medical_conditions.join(', ')
                    : 'None'}
                </p>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Current Medications</label>
              {editMode ? (
                <textarea
                  value={formData.medical_profile.current_medications}
                  onChange={(e) => setFormData({
                    ...formData,
                    medical_profile: { ...formData.medical_profile, current_medications: e.target.value }
                  })}
                  placeholder="List any current medications"
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                  rows={2}
                />
              ) : (
                <p className="text-foreground mt-1">
                  {formData.medical_profile.current_medications || 'None'}
                </p>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Allergies</label>
              {editMode ? (
                <input
                  type="text"
                  value={formData.medical_profile.allergies}
                  onChange={(e) => setFormData({
                    ...formData,
                    medical_profile: { ...formData.medical_profile, allergies: e.target.value }
                  })}
                  placeholder="e.g., Peanuts, Shellfish"
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                />
              ) : (
                <p className="text-foreground mt-1">
                  {formData.medical_profile.allergies || 'None'}
                </p>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Previous Injuries</label>
              {editMode ? (
                <input
                  type="text"
                  value={(formData.medical_profile.injuries || []).join(', ')}
                  onChange={(e) => setFormData({
                    ...formData,
                    medical_profile: {
                      ...formData.medical_profile,
                      injuries: e.target.value.split(',').map(s => s.trim()).filter(Boolean),
                    }
                  })}
                  placeholder="e.g., Knee injury, Back strain (comma separated)"
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                />
              ) : (
                <p className="text-foreground mt-1">
                  {formData.medical_profile.injuries?.length > 0
                    ? formData.medical_profile.injuries.join(', ')
                    : 'None'}
                </p>
              )}
            </div>
          </div>
        )}

        {activeTab === 'physical' && (
          <div className="bg-card rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-foreground">Physical Stats</h3>
              {!editMode ? (
                <Button onClick={() => setEditMode(true)} size="sm" variant="outline">
                  <Edit2 className="h-4 w-4 mr-2" />
                  Edit
                </Button>
              ) : (
                <div className="flex gap-2">
                  <Button onClick={() => setEditMode(false)} size="sm" variant="outline">
                    Cancel
                  </Button>
                  <Button onClick={handleSave} size="sm" disabled={saving}>
                    {saving ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Save className="h-4 w-4 mr-2" />}
                    Save
                  </Button>
                </div>
              )}
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-muted-foreground">Height (cm)</label>
                {editMode ? (
                  <input
                    type="number"
                    value={formData.physical_profile.height || ''}
                    onChange={(e) => setFormData({
                      ...formData,
                      physical_profile: { ...formData.physical_profile, height: parseFloat(e.target.value) }
                    })}
                    className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                  />
                ) : (
                  <p className="text-foreground mt-1">{formData.physical_profile.height || '-'} cm</p>
                )}
              </div>
              <div>
                <label className="text-sm font-medium text-muted-foreground">Weight (kg)</label>
                {editMode ? (
                  <input
                    type="number"
                    value={formData.physical_profile.weight || ''}
                    onChange={(e) => setFormData({
                      ...formData,
                      physical_profile: { ...formData.physical_profile, weight: parseFloat(e.target.value) }
                    })}
                    className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                  />
                ) : (
                  <p className="text-foreground mt-1">{formData.physical_profile.weight || '-'} kg</p>
                )}
              </div>
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Blood Group</label>
              {editMode ? (
                <select
                  value={formData.physical_profile.blood_group}
                  onChange={(e) => setFormData({
                    ...formData,
                    physical_profile: { ...formData.physical_profile, blood_group: e.target.value }
                  })}
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                >
                  <option value="">Select blood group</option>
                  <option value="A+">A+</option>
                  <option value="A-">A-</option>
                  <option value="B+">B+</option>
                  <option value="B-">B-</option>
                  <option value="AB+">AB+</option>
                  <option value="AB-">AB-</option>
                  <option value="O+">O+</option>
                  <option value="O-">O-</option>
                </select>
              ) : (
                <p className="text-foreground mt-1">{formData.physical_profile.blood_group || 'Not specified'}</p>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Date of Birth</label>
              {editMode ? (
                <input
                  type="date"
                  value={formData.physical_profile.date_of_birth}
                  onChange={(e) => setFormData({
                    ...formData,
                    physical_profile: { ...formData.physical_profile, date_of_birth: e.target.value }
                  })}
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                />
              ) : (
                <p className="text-foreground mt-1">
                  {formData.physical_profile.date_of_birth
                    ? new Date(formData.physical_profile.date_of_birth).toLocaleDateString()
                    : 'Not specified'}
                </p>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Gender</label>
              {editMode ? (
                <select
                  value={formData.physical_profile.gender}
                  onChange={(e) => setFormData({
                    ...formData,
                    physical_profile: { ...formData.physical_profile, gender: e.target.value }
                  })}
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                >
                  <option value="">Select gender</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </select>
              ) : (
                <p className="text-foreground mt-1 capitalize">
                  {formData.physical_profile.gender || 'Not specified'}
                </p>
              )}
            </div>
            {formData.physical_profile.height > 0 && formData.physical_profile.weight > 0 && (
              <div className="pt-4 border-t border-border">
                <label className="text-sm font-medium text-muted-foreground">BMI</label>
                <p className="text-2xl font-bold text-primary mt-1">
                  {(formData.physical_profile.weight / Math.pow(formData.physical_profile.height / 100, 2)).toFixed(1)}
                </p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'emergency' && (
          <div className="bg-card rounded-xl p-5 shadow-sm space-y-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-foreground">Emergency Contact</h3>
              {!editMode ? (
                <Button onClick={() => setEditMode(true)} size="sm" variant="outline">
                  <Edit2 className="h-4 w-4 mr-2" />
                  Edit
                </Button>
              ) : (
                <div className="flex gap-2">
                  <Button onClick={() => setEditMode(false)} size="sm" variant="outline">
                    Cancel
                  </Button>
                  <Button onClick={handleSave} size="sm" disabled={saving}>
                    {saving ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Save className="h-4 w-4 mr-2" />}
                    Save
                  </Button>
                </div>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Full Name</label>
              {editMode ? (
                <input
                  type="text"
                  value={formData.emergency_contact.full_name}
                  onChange={(e) => setFormData({
                    ...formData,
                    emergency_contact: { ...formData.emergency_contact, full_name: e.target.value }
                  })}
                  placeholder="Emergency contact name"
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                />
              ) : (
                <p className="text-foreground mt-1">{formData.emergency_contact.full_name || 'Not specified'}</p>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Phone Number</label>
              {editMode ? (
                <input
                  type="tel"
                  value={formData.emergency_contact.phone_number}
                  onChange={(e) => setFormData({
                    ...formData,
                    emergency_contact: { ...formData.emergency_contact, phone_number: e.target.value }
                  })}
                  placeholder="+1234567890"
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                />
              ) : (
                <p className="text-foreground mt-1">{formData.emergency_contact.phone_number || 'Not specified'}</p>
              )}
            </div>
            <div>
              <label className="text-sm font-medium text-muted-foreground">Relationship</label>
              {editMode ? (
                <select
                  value={formData.emergency_contact.relationship}
                  onChange={(e) => setFormData({
                    ...formData,
                    emergency_contact: { ...formData.emergency_contact, relationship: e.target.value }
                  })}
                  className="w-full mt-1 px-3 py-2 border border-border rounded-lg bg-background"
                >
                  <option value="">Select relationship</option>
                  <option value="Spouse">Spouse</option>
                  <option value="Parent">Parent</option>
                  <option value="Sibling">Sibling</option>
                  <option value="Friend">Friend</option>
                  <option value="Other">Other</option>
                </select>
              ) : (
                <p className="text-foreground mt-1">{formData.emergency_contact.relationship || 'Not specified'}</p>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Edit Profile Dialog */}
      {showEditProfile && (
        <MemberEditProfile
          onClose={() => setShowEditProfile(false)}
          onSuccess={handleEditProfileSuccess}
        />
      )}
    </div>
  );
}

export default function MemberPanel() {
  return (
    <div className="flex flex-col h-screen">
      <RoleBasedNavigation />
      <div className="flex-1 overflow-auto">
        <Routes>
          <Route index element={<MemberDashboard />} />
          <Route path="workouts" element={<MemberWorkouts />} />
          <Route path="workouts/:id" element={<WorkoutDetail />} />
          <Route path="today" element={<TodaysWorkout />} />
          <Route path="library" element={<MemberLibrary />} />
          <Route path="checkin" element={<MemberCheckIn />} />
          <Route path="membership" element={<MembershipPlans />} />
          <Route path="profile" element={<MemberProfile />} />
          <Route path="*" element={<Navigate to="/member" replace />} />
        </Routes>
      </div>
    </div>
  );
}
