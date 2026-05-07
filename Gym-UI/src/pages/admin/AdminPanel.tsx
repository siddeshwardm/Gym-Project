import React, { useEffect, useState } from 'react';
import { Routes, Route, Navigate, Link } from 'react-router-dom';
import { MobileLayout } from '@/components/mobile/MobileLayout';
import { BottomNav } from '@/components/mobile/BottomNav';
import { RoleBasedNavigation } from '@/components/RoleBasedNavigation';
import { useAuth } from '@/contexts/AuthContext';
import { Avatar } from '@/components/mobile/Avatar';
import { StatCard } from '@/components/mobile/StatCard';
import { StatusBadge } from '@/components/mobile/StatusBadge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Switch } from '@/components/ui/switch';
import { adminService, type AdminDashboardResponse } from '@/api/adminService';
import apiClient from '@/api/client';
import { AdminQRCodeManager } from '@/components/admin/AdminQRCodeManager';
import { AdminAttendance } from '@/components/admin/AdminAttendance';
import { UserProfileView } from '@/components/admin/UserProfileView';
import { AdminAnalytics } from '@/components/admin/AdminAnalytics';
import { AdminProfile } from '@/components/admin/AdminProfile';
import { NotificationsModal } from '@/components/Notifications';
import { toast } from 'sonner';
import {
  Home,
  Users,
  Dumbbell,
  Settings,
  Bell,
  TrendingUp,
  UserCheck,
  CreditCard,
  Plus,
  ChevronRight,
  Search,
  MoreVertical,
  User,
  ChevronDown,
  Loader2,
  Trash2,
  Edit,
  X,
  Mail,
  Phone,
  Lock,
  UserPlus,
  AlertCircle,
  QrCode,
  Eye,
  Building2,
  CalendarDays,
  CheckCircle,
  Clock,
  MessageSquare,
  Receipt,
  RotateCcw,
  Save,
  ShieldCheck,
} from 'lucide-react';
import type { User as UserType, Category } from '@/types/gym';

const navItems = [
  { icon: Home, label: 'Home', path: '/admin' },
  { icon: UserCheck, label: 'Attendance', path: '/admin/attendance' },
  { icon: Users, label: 'Users', path: '/admin/users' },
  { icon: Settings, label: 'Settings', path: '/admin/settings' },
];

function AdminDashboard() {
  const { user, logout } = useAuth();
  const [dashboard, setDashboard] = useState<AdminDashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [previousCounts, setPreviousCounts] = useState<{ members: number; trainers: number }>({
    members: 0,
    trainers: 0,
  });
  const [newUsersAlert, setNewUsersAlert] = useState<{ count: number; type: 'member' | 'trainer' } | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const data = await adminService.getDashboard();
        setDashboard(data);

        // Check for new users
        if (previousCounts.members > 0 || previousCounts.trainers > 0) {
          const newMembers = (data.total_members || 0) - previousCounts.members;
          const newTrainers = (data.total_trainers || 0) - previousCounts.trainers;

          console.log(`[Dashboard] Members: ${data.total_members}, Previous: ${previousCounts.members}, New: ${newMembers}`);
          console.log(`[Dashboard] Trainers: ${data.total_trainers}, Previous: ${previousCounts.trainers}, New: ${newTrainers}`);

          if (newMembers > 0) {
            setNewUsersAlert({ count: newMembers, type: 'member' });
            toast.success(`🎉 ${newMembers} new member(s) joined!`);
            console.log(`[Dashboard] Detected ${newMembers} NEW MEMBERS!`);
          }
          if (newTrainers > 0) {
            setNewUsersAlert({ count: newTrainers, type: 'trainer' });
            toast.success(`🎉 ${newTrainers} new trainer(s) joined!`);
            console.log(`[Dashboard] Detected ${newTrainers} NEW TRAINERS!`);
          }
        }

        // Update previous counts
        setPreviousCounts({
          members: data.total_members || 0,
          trainers: data.total_trainers || 0,
        });
      } catch (error) {
        console.error('Failed to fetch dashboard:', error);
      } finally {
        setLoading(false);
      }
    };

    // Initial fetch
    fetchData();

    // Set up polling to check for new users every 5 seconds
    const pollInterval = setInterval(fetchData, 5000);

    return () => clearInterval(pollInterval);
  }, [previousCounts.members, previousCounts.trainers]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-secondary" />
      </div>
    );
  }

  return (
    <div className="px-4 py-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <p className="text-muted-foreground text-sm">Admin Panel</p>
          <h1 className="text-2xl font-bold text-foreground">Dashboard</h1>
        </div>
        <div className="flex items-center gap-3">
          <button className="relative p-2 rounded-full bg-card shadow-sm">
            <Bell className="h-5 w-5 text-muted-foreground" />
            <span className="absolute top-1 right-1 w-2 h-2 bg-secondary rounded-full" />
          </button>
          <Avatar src={user?.avatar} name={user?.name || 'Admin'} size="md" />
        </div>
      </div>

      {/* New Users Alert Banner */}
      {newUsersAlert && (
        <div className="bg-green-50 border border-green-200 rounded-xl p-4 flex items-start justify-between">
          <div className="flex items-start gap-3">
            <div className="w-3 h-3 bg-green-500 rounded-full mt-2 animate-pulse" />
            <div>
              <p className="font-semibold text-green-900">
                {newUsersAlert.count} New {newUsersAlert.type === 'member' ? 'Member' : 'Trainer'}
                {newUsersAlert.count > 1 ? 's' : ''} Joined!
              </p>
              <p className="text-sm text-green-700">Check the Users page to view their details</p>
            </div>
          </div>
          <button
            onClick={() => setNewUsersAlert(null)}
            className="text-green-500 hover:text-green-700"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-3">
        <StatCard
          icon={Users}
          label="Total Members"
          value={dashboard?.total_members || 0}
          variant="primary"
          showBadge={newUsersAlert?.type === 'member'}
        />
        <StatCard
          icon={UserCheck}
          label="Total Trainers"
          value={dashboard?.total_trainers || 0}
          variant="secondary"
          showBadge={newUsersAlert?.type === 'trainer'}
        />
        <StatCard
          icon={TrendingUp}
          label="Today's Attendance"
          value={dashboard?.today_attendance || 0}
          variant="success"
        />
        <StatCard
          icon={CreditCard}
          label="Active Plans"
          value={dashboard?.active_memberships || 0}
          variant="accent"
        />
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-2 gap-3">
        <Link to="/admin/qr-code">
          <Button className="w-full h-14 rounded-xl bg-secondary text-secondary-foreground font-semibold">
            <QrCode className="h-5 w-5 mr-2" />
            QR Code
          </Button>
        </Link>
        <Link to="/admin/users">
          <Button variant="outline" className="w-full h-14 rounded-xl font-semibold">
            <Users className="h-5 w-5 mr-2" />
            View Users
          </Button>
        </Link>
      </div>

      {/* Secondary Actions */}
      <div className="grid grid-cols-2 gap-3">
        <Link to="/admin/library">
          <Button variant="outline" className="w-full h-12 rounded-xl font-medium">
            <Dumbbell className="h-4 w-4 mr-2" />
            Library
          </Button>
        </Link>
        <Link to="/admin/settings">
          <Button variant="outline" className="w-full h-12 rounded-xl font-medium">
            <Settings className="h-4 w-4 mr-2" />
            Settings
          </Button>
        </Link>
      </div>

      {/* Recent Activity */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-lg font-semibold text-foreground">Recent Activity</h3>
          <button className="text-sm text-secondary font-medium">View all</button>
        </div>
        <div className="space-y-3">
          {dashboard?.recent_activities?.slice(0, 3).map((item, i) => (
            <div
              key={i}
              className="bg-card rounded-xl p-4 flex items-center justify-between shadow-sm"
            >
              <div>
                <p className="font-medium text-foreground">{item.action}</p>
                <p className="text-sm text-muted-foreground">{item.user}</p>
              </div>
              <span className="text-xs text-muted-foreground">{item.time}</span>
            </div>
          )) || (
            <div className="bg-card rounded-xl p-4 text-center text-muted-foreground">
              No recent activity
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function AdminUsers() {
  const [users, setUsers] = useState<UserType[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [activeTab, setActiveTab] = useState<'all' | 'trainer' | 'member'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [showEditDialog, setShowEditDialog] = useState(false);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [selectedUser, setSelectedUser] = useState<UserType | null>(null);
  const [previousUserCount, setPreviousUserCount] = useState<number>(0);
  const [showNewUsersBadge, setShowNewUsersBadge] = useState(false);

  const fetchUsers = async (silent = false) => {
    if (!silent) setLoading(true);
    setRefreshing(true);
    try {
      const role = activeTab === 'all' ? undefined : activeTab;
      // Add cache-busting parameter with current timestamp
      const timestamp = new Date().getTime();
      const response: any = await apiClient.get('/dashboard/admin/users', { 
        params: {
          ...(role ? { role } : {}),
          _t: timestamp, // Cache buster
        },
      });
      
      const newData = Array.isArray(response) ? response : (response?.users || response?.data || []);
      const currentCount = newData.length;

      console.log(`[Users Tab] Fetched ${currentCount} ${activeTab} users. Previous count was ${previousUserCount}`);

      // Check if new users were added (only if we had previous data)
      if (previousUserCount > 0 && currentCount > previousUserCount) {
        const newUserCount = currentCount - previousUserCount;
        console.log(`[Users Tab] Detected ${newUserCount} NEW USERS!`);
        
        toast.success(
          `🎉 ${newUserCount} new ${
            newUserCount > 1 ? (activeTab === 'trainer' ? 'trainers' : activeTab === 'member' ? 'members' : 'users') : (activeTab === 'trainer' ? 'trainer' : activeTab === 'member' ? 'member' : 'user')
          } joined!`
        );
        setShowNewUsersBadge(true);
        setTimeout(() => setShowNewUsersBadge(false), 5000);
      }

      setUsers(newData);
      setPreviousUserCount(currentCount);
    } catch (error) {
      console.error('Failed to fetch users:', error);
      if (!silent) {
        toast.error('Failed to fetch users');
      }
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  // Initial fetch on mount
  useEffect(() => {
    fetchUsers(true);
  }, []);

  // Fetch when tab changes
  useEffect(() => {
    if (previousUserCount > 0) {
      fetchUsers(true);
    }
  }, [activeTab]);

  // Set up auto-polling every 1.5 seconds for real-time updates
  useEffect(() => {
    const pollInterval = setInterval(() => {
      fetchUsers(true); // Silent mode - no loading spinner
    }, 1500);

    return () => clearInterval(pollInterval);
  }, [previousUserCount, activeTab]);

  const handleToggleActive = async (userId: string) => {
    try {
      const result = await adminService.toggleUserActive(userId);
      setUsers(users.map(u =>
        u.id === userId ? { ...u, is_active: result.is_active } : u
      ));
      toast.success(result.message);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to update user');
    }
  };

  const handleDeleteUser = async () => {
    if (!selectedUser) return;
    try {
      await adminService.deleteUser(selectedUser.id);
      setUsers(users.filter(u => u.id !== selectedUser.id));
      setPreviousUserCount(previousUserCount - 1);
      toast.success('User deleted successfully');
      setShowDeleteDialog(false);
      setSelectedUser(null);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to delete user');
    }
  };

  const handleManualRefresh = async () => {
    await fetchUsers(false);
    toast.success('Users list refreshed');
  };

  const filteredUsers = Array.isArray(users) ? users.filter(u =>
    u.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    u.email?.toLowerCase().includes(searchQuery.toLowerCase())
  ) : [];

  return (
    <div className="px-4 py-6 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold text-foreground">Users</h1>
          {showNewUsersBadge && (
            <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-green-100 text-green-700 text-xs font-semibold animate-pulse">
              <span className="w-2 h-2 bg-green-500 rounded-full" />
              Live
            </span>
          )}
        </div>
        <button
          onClick={handleManualRefresh}
          disabled={refreshing}
          className="p-2 rounded-lg hover:bg-muted disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          title="Refresh users list"
        >
          <svg
            className={`w-5 h-5 text-secondary ${refreshing ? 'animate-spin' : ''}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
            />
          </svg>
        </button>
      </div>

      {/* Live User Count */}
      <div className="bg-blue-50 border border-blue-200 rounded-xl p-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
          <span className="text-sm font-semibold text-blue-900">Live User Tracking (Updates every 1.5s)</span>
        </div>
        <span className="text-lg font-bold text-blue-700">{previousUserCount} {activeTab === 'trainer' ? 'Trainer' : activeTab === 'member' ? 'Member' : 'User'}
          {previousUserCount !== 1 ? 's' : ''}</span>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
        <Input
          type="text"
          placeholder="Search users..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="pl-10 h-12 rounded-xl"
        />
      </div>

      {/* Tabs */}
      <div className="flex gap-2">
        {[
          { key: 'all', label: 'All Users' },
          { key: 'trainer', label: 'Trainers' },
          { key: 'member', label: 'Members' },
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key as any)}
            className={`px-4 py-2 rounded-full text-sm font-medium transition-colors ${
              activeTab === tab.key
                ? 'bg-secondary text-secondary-foreground'
                : 'bg-card text-muted-foreground hover:bg-muted'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* User List */}
      {loading ? (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-secondary" />
        </div>
      ) : (
        <div className="space-y-3">
          {filteredUsers.length > 0 ? (
            filteredUsers.map((user) => (
              <div
                key={user.id}
                className="bg-card rounded-xl p-4 flex items-center gap-3 shadow-sm hover:shadow-md transition-shadow"
              >
                <Avatar
                  src={user.avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${user.name}`}
                  name={user.name}
                  size="md"
                  online={user.is_active}
                />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <p className="font-medium text-foreground truncate">{user.name}</p>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-muted text-muted-foreground capitalize">
                      {user.role}
                    </span>
                    {user.is_active && (
                      <span className="text-xs px-2 py-0.5 rounded-full bg-green-100 text-green-700 font-semibold flex items-center gap-1">
                        <span className="w-1.5 h-1.5 bg-green-500 rounded-full" />
                        Online
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-muted-foreground truncate">{user.email}</p>
                </div>
                <button
                  onClick={() => handleToggleActive(user.id)}
                  className="p-2"
                >
                  <StatusBadge status={user.is_active ? 'active' : 'inactive'} />
                </button>
                <div className="flex gap-1">
                  <button
                    className="p-2 rounded-lg hover:bg-muted"
                    onClick={() => {
                      setSelectedUser(user);
                      setShowEditDialog(true);
                    }}
                    title="View Profile"
                  >
                    <Eye className="h-4 w-4 text-muted-foreground" />
                  </button>
                  <button
                    className="p-2 rounded-lg hover:bg-destructive/10"
                    onClick={() => {
                      setSelectedUser(user);
                      setShowDeleteDialog(true);
                    }}
                    title="Delete User"
                  >
                    <Trash2 className="h-4 w-4 text-destructive" />
                  </button>
                </div>
              </div>
            ))
          ) : (
            <div className="bg-card rounded-2xl p-8 text-center">
              <Users className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
              <p className="text-muted-foreground">No users found</p>
            </div>
          )}
        </div>
      )}

      {/* Edit User Dialog */}
      {showEditDialog && selectedUser && (
        <EditUserDialog
          user={selectedUser}
          onClose={() => {
            setShowEditDialog(false);
            setSelectedUser(null);
          }}
          onSuccess={() => {
            fetchUsers(true);
            setShowEditDialog(false);
            setSelectedUser(null);
          }}
        />
      )}

      {/* Delete Confirmation Dialog */}
      {showDeleteDialog && selectedUser && (
        <DeleteConfirmDialog
          user={selectedUser}
          onClose={() => {
            setShowDeleteDialog(false);
            setSelectedUser(null);
          }}
          onConfirm={handleDeleteUser}
        />
      )}
    </div>
  );
}

function CreateUserDialog({ onClose, onSuccess }: { onClose: () => void; onSuccess: () => void }) {
  const [formData, setFormData] = useState({
    role: 'member' as 'member' | 'trainer',
    name: '',
    email: '',
    phone_number: '',
    password: '',
  });
  const [creating, setCreating] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      await adminService.createUser(formData);
      toast.success('User created successfully');
      onSuccess();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to create user');
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-background rounded-2xl max-w-md w-full p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <UserPlus className="h-5 w-5 text-secondary" />
            <h2 className="text-xl font-bold text-foreground">Create User</h2>
          </div>
          <button onClick={onClose} className="p-1 rounded-lg hover:bg-muted">
            <X className="h-5 w-5 text-muted-foreground" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="text-sm font-medium text-foreground">Role</label>
            <div className="flex gap-2 mt-1">
              {['member', 'trainer'].map((role) => (
                <button
                  key={role}
                  type="button"
                  onClick={() => setFormData({ ...formData, role: role as any })}
                  className={`flex-1 p-3 rounded-xl text-sm font-medium transition-colors ${
                    formData.role === role
                      ? 'bg-secondary text-secondary-foreground'
                      : 'bg-muted text-muted-foreground'
                  }`}
                >
                  {role.charAt(0).toUpperCase() + role.slice(1)}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-foreground">Name</label>
            <div className="relative mt-1">
              <User className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              <Input
                type="text"
                required
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="Full name"
                className="pl-10 h-12 rounded-xl"
              />
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-foreground">Email</label>
            <div className="relative mt-1">
              <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              <Input
                type="email"
                required
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="email@example.com"
                className="pl-10 h-12 rounded-xl"
              />
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-foreground">Phone Number (Optional)</label>
            <div className="relative mt-1">
              <Phone className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              <Input
                type="tel"
                value={formData.phone_number}
                onChange={(e) => setFormData({ ...formData, phone_number: e.target.value })}
                placeholder="+1 234 567 8900"
                className="pl-10 h-12 rounded-xl"
              />
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-foreground">Password</label>
            <div className="relative mt-1">
              <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              <Input
                type="password"
                required
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                placeholder="••••••••"
                className="pl-10 h-12 rounded-xl"
              />
            </div>
          </div>

          <div className="flex gap-3 pt-2">
            <Button
              type="button"
              variant="outline"
              onClick={onClose}
              className="flex-1 h-12 rounded-xl"
            >
              Cancel
            </Button>
            <Button
              type="submit"
              disabled={creating}
              className="flex-1 h-12 rounded-xl bg-secondary text-secondary-foreground"
            >
              {creating ? (
                <>
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Creating...
                </>
              ) : (
                'Create User'
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}

function EditUserDialog({ user, onClose, onSuccess }: { user: UserType; onClose: () => void; onSuccess: () => void }) {
  return (
    <UserProfileView
      userId={user.id}
      onClose={onClose}
      onDelete={onSuccess}
    />
  );
}

function DeleteConfirmDialog({ user, onClose, onConfirm }: { user: UserType; onClose: () => void; onConfirm: () => void }) {
  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-background rounded-2xl max-w-md w-full p-6 space-y-4">
        <div className="flex items-center gap-3">
          <div className="p-3 rounded-full bg-destructive/10">
            <AlertCircle className="h-6 w-6 text-destructive" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-foreground">Delete User</h2>
            <p className="text-sm text-muted-foreground">This action cannot be undone</p>
          </div>
        </div>

        <div className="bg-card rounded-xl p-4">
          <p className="text-foreground mb-2">Are you sure you want to delete this user?</p>
          <div className="flex items-center gap-3">
            <Avatar
              src={user.avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${user.name}`}
              name={user.name}
              size="md"
            />
            <div>
              <p className="font-medium text-foreground">{user.name}</p>
              <p className="text-sm text-muted-foreground">{user.email}</p>
            </div>
          </div>
        </div>

        <div className="flex gap-3">
          <Button
            variant="outline"
            onClick={onClose}
            className="flex-1 h-12 rounded-xl"
          >
            Cancel
          </Button>
          <Button
            onClick={onConfirm}
            className="flex-1 h-12 rounded-xl bg-destructive text-destructive-foreground hover:bg-destructive/90"
          >
            Delete
          </Button>
        </div>
      </div>
    </div>
  );
}

function AdminLibrary() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState<string | null>(null);
  const [expandedSubtype, setExpandedSubtype] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [categoryName, setCategoryName] = useState('');
  const [categoryDescription, setCategoryDescription] = useState('');
  const [categoryImage, setCategoryImage] = useState('');
  const [adding, setAdding] = useState(false);
  const [showSubtypeModal, setShowSubtypeModal] = useState(false);
  const [selectedCategoryId, setSelectedCategoryId] = useState<string | null>(null);
  const [subtypeName, setSubtypeName] = useState('');
  const [addingSubtype, setAddingSubtype] = useState(false);
  const [showExerciseModal, setShowExerciseModal] = useState(false);
  const [selectedSubtypeId, setSelectedSubtypeId] = useState<string | null>(null);
  const [exerciseName, setExerciseName] = useState('');
  const [exerciseDescription, setExerciseDescription] = useState('');
  const [exerciseSets, setExerciseSets] = useState(3);
  const [exerciseReps, setExerciseReps] = useState(12);
  const [addingExercise, setAddingExercise] = useState(false);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const data = await adminService.getCategories();
        setCategories(data || []);
      } catch (error) {
        console.error('Failed to fetch categories:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchCategories();
  }, []);

  const handleDeleteCategory = async (categoryId: string) => {
    try {
      await adminService.deleteCategory(categoryId);
      setCategories(categories.filter(c => c.id !== categoryId));
      toast.success('Category deleted');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to delete category');
    }
  };

  const handleAddCategory = async () => {
    if (!categoryName.trim()) {
      toast.error('Category name is required');
      return;
    }
    setAdding(true);
    try {
      const newCategory = await adminService.createCategory({
        name: categoryName,
        description: categoryDescription,
        image_url: categoryImage || 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=400',
      });
      setCategories([...categories, newCategory]);
      toast.success('Category added successfully');
      setShowAddModal(false);
      setCategoryName('');
      setCategoryDescription('');
      setCategoryImage('');
    } catch (error: any) {
      console.error('Failed to add category:', error);
      toast.error(error.response?.data?.detail || 'Failed to add category');
    } finally {
      setAdding(false);
    }
  };

  const handleAddSubtype = async () => {
    if (!subtypeName.trim() || !selectedCategoryId) {
      toast.error('Subtype name is required');
      return;
    }
    setAddingSubtype(true);
    try {
      const newSubtype = await adminService.createSubtype(selectedCategoryId, {
        name: subtypeName,
        description: subtypeName,
      });
      
      setCategories(
        categories.map(cat =>
          cat.id === selectedCategoryId
            ? { ...cat, subtypes: [...(cat.subtypes || []), newSubtype] }
            : cat
        )
      );
      
      toast.success('Subtype added successfully');
      setShowSubtypeModal(false);
      setSubtypeName('');
      setSelectedCategoryId(null);
    } catch (error: any) {
      console.error('Failed to add subtype:', error);
      toast.error(error.response?.data?.detail || 'Failed to add subtype');
    } finally {
      setAddingSubtype(false);
    }
  };

  const openAddExercise = (categoryId: string, subtypeId: string) => {
    setSelectedCategoryId(categoryId);
    setSelectedSubtypeId(subtypeId);
    setExerciseName('');
    setExerciseDescription('');
    setExerciseSets(3);
    setExerciseReps(12);
    setShowExerciseModal(true);
  };

  const handleAddExercise = async () => {
    if (!selectedCategoryId || !selectedSubtypeId || !exerciseName.trim()) {
      toast.error('Exercise name is required');
      return;
    }

    setAddingExercise(true);
    try {
      const created = await adminService.createExercise(selectedCategoryId, selectedSubtypeId, {
        name: exerciseName,
        description: exerciseDescription || undefined,
        default_sets: exerciseSets,
        default_reps: exerciseReps,
      });

      setCategories(
        categories.map(cat =>
          cat.id !== selectedCategoryId
            ? cat
            : {
                ...cat,
                subtypes: (cat.subtypes || []).map(st =>
                  st.id !== selectedSubtypeId
                    ? st
                    : { ...st, exercises: [...(st.exercises || []), created] }
                ),
              }
        )
      );

      toast.success('Exercise added successfully');
      setShowExerciseModal(false);
      setSelectedSubtypeId(null);
    } catch (error: any) {
      console.error('Failed to add exercise:', error);
      toast.error(error.response?.data?.detail || 'Failed to add exercise');
    } finally {
      setAddingExercise(false);
    }
  };

  const handleDeleteExercise = async (categoryId: string, subtypeId: string, exerciseId: string) => {
    try {
      await adminService.deleteExercise(categoryId, subtypeId, exerciseId);
      setCategories(
        categories.map(cat =>
          cat.id !== categoryId
            ? cat
            : {
                ...cat,
                subtypes: (cat.subtypes || []).map(st =>
                  st.id !== subtypeId
                    ? st
                    : { ...st, exercises: (st.exercises || []).filter(ex => ex.id !== exerciseId) }
                ),
              }
        )
      );
      toast.success('Exercise deleted');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to delete exercise');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-secondary" />
      </div>
    );
  }

  return (
    <div className="px-4 py-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-foreground">Workout Library</h1>
        <Button 
          size="sm" 
          className="rounded-xl bg-secondary text-secondary-foreground"
          onClick={() => setShowAddModal(true)}
        >
          <Plus className="h-4 w-4 mr-1" />
          Add
        </Button>
      </div>

      <div className="space-y-3">
        {categories.length > 0 ? (
          categories.map((cat) => (
            <div key={cat.id} className="bg-card rounded-xl shadow-sm overflow-hidden">
              <button
                onClick={() => setExpanded(expanded === cat.id ? null : cat.id)}
                className="w-full p-4 flex items-center justify-between"
              >
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-secondary/10">
                    <Dumbbell className="h-5 w-5 text-secondary" />
                  </div>
                  <div className="text-left">
                    <p className="font-medium text-foreground">{cat.name}</p>
                    <p className="text-sm text-muted-foreground">
                      {cat.subtypes?.length || 0} subtypes
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDeleteCategory(cat.id);
                    }}
                    className="p-2 rounded-lg hover:bg-destructive/10 text-destructive"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                  <ChevronDown
                    className={`h-5 w-5 text-muted-foreground transition-transform ${
                      expanded === cat.id ? 'rotate-180' : ''
                    }`}
                  />
                </div>
              </button>

              {expanded === cat.id && (
                <div className="px-4 pb-4 space-y-2">
                  {cat.subtypes?.map((subtype) => (
                    <div key={subtype.id} className="rounded-lg overflow-hidden">
                      <button
                        onClick={() => setExpandedSubtype(expandedSubtype === subtype.id ? null : subtype.id)}
                        className="w-full p-3 pl-12 text-left rounded-lg bg-muted/50 hover:bg-muted flex items-center justify-between"
                      >
                        <span className="text-sm text-foreground">{subtype.name}</span>
                        <span className="text-xs text-muted-foreground">
                          {subtype.exercises?.length || 0} exercises
                        </span>
                      </button>

                      {expandedSubtype === subtype.id && (
                        <div className="mt-2 ml-12 space-y-2">
                          {(subtype.exercises || []).length > 0 ? (
                            (subtype.exercises || []).map((ex) => (
                              <div
                                key={ex.id}
                                className="p-3 rounded-lg bg-background border border-border flex items-center justify-between"
                              >
                                <div>
                                  <p className="text-sm font-medium text-foreground">{ex.name}</p>
                                  <p className="text-xs text-muted-foreground">
                                    {ex.default_sets} sets × {ex.default_reps} reps
                                  </p>
                                </div>
                                <button
                                  onClick={() => handleDeleteExercise(cat.id, subtype.id, ex.id)}
                                  className="p-2 rounded-lg hover:bg-destructive/10 text-destructive"
                                  title="Delete exercise"
                                >
                                  <Trash2 className="h-4 w-4" />
                                </button>
                              </div>
                            ))
                          ) : (
                            <p className="text-sm text-muted-foreground py-1">No exercises</p>
                          )}

                          <button
                            onClick={() => openAddExercise(cat.id, subtype.id)}
                            className="w-full p-3 text-left rounded-lg border-2 border-dashed border-border hover:border-secondary flex items-center gap-2 text-muted-foreground"
                          >
                            <Plus className="h-4 w-4" />
                            <span className="text-sm">Add Exercise</span>
                          </button>
                        </div>
                      )}
                    </div>
                  )) || (
                    <p className="text-center text-muted-foreground text-sm py-2">
                      No subtypes
                    </p>
                  )}
                  <button 
                    onClick={() => {
                      setSelectedCategoryId(cat.id);
                      setShowSubtypeModal(true);
                    }}
                    className="w-full p-3 pl-12 text-left rounded-lg border-2 border-dashed border-border hover:border-secondary flex items-center gap-2 text-muted-foreground"
                  >
                    <Plus className="h-4 w-4" />
                    <span className="text-sm">Add Subtype</span>
                  </button>
                </div>
              )}
            </div>
          ))
        ) : (
          <div className="bg-card rounded-2xl p-8 text-center">
            <Dumbbell className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
            <p className="text-muted-foreground">No categories found</p>
            <Button 
              className="mt-4" 
              variant="outline"
              onClick={() => setShowAddModal(true)}
            >
              <Plus className="h-4 w-4 mr-2" />
              Add Category
            </Button>
          </div>
        )}
      </div>

      {/* Add Category Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/50 flex items-end z-50">
          <div className="bg-background w-full rounded-t-2xl p-6 space-y-4 animate-in slide-in-from-bottom">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-foreground">Add Category</h2>
              <button
                onClick={() => setShowAddModal(false)}
                className="p-2 rounded-lg hover:bg-muted"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-foreground">Category Name *</label>
                <Input
                  value={categoryName}
                  onChange={(e) => setCategoryName(e.target.value)}
                  placeholder="e.g., Cardio, Strength, Flexibility"
                  className="mt-1"
                />
              </div>

              <div>
                <label className="text-sm font-medium text-foreground">Description</label>
                <Input
                  value={categoryDescription}
                  onChange={(e) => setCategoryDescription(e.target.value)}
                  placeholder="Brief description of the category"
                  className="mt-1"
                />
              </div>

              <div>
                <label className="text-sm font-medium text-foreground">Image URL</label>
                <Input
                  value={categoryImage}
                  onChange={(e) => setCategoryImage(e.target.value)}
                  placeholder="https://images.unsplash.com/..."
                  className="mt-1"
                />
              </div>
            </div>

            <div className="flex gap-2 pt-4">
              <Button
                variant="outline"
                className="flex-1"
                onClick={() => setShowAddModal(false)}
              >
                Cancel
              </Button>
              <Button
                className="flex-1 bg-secondary text-secondary-foreground"
                onClick={handleAddCategory}
                disabled={adding}
              >
                {adding ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Adding...
                  </>
                ) : (
                  'Add Category'
                )}
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Add Subtype Modal */}
      {showSubtypeModal && (
        <div className="fixed inset-0 bg-black/50 flex items-end z-50">
          <div className="bg-background w-full rounded-t-2xl p-6 space-y-4 animate-in slide-in-from-bottom">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-foreground">Add Subtype</h2>
              <button
                onClick={() => setShowSubtypeModal(false)}
                className="p-2 rounded-lg hover:bg-muted"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-foreground">Subtype Name *</label>
                <Input
                  value={subtypeName}
                  onChange={(e) => setSubtypeName(e.target.value)}
                  placeholder="e.g., Running, Cycling, Swimming"
                  className="mt-1"
                />
              </div>
            </div>

            <div className="flex gap-2 pt-4">
              <Button
                variant="outline"
                className="flex-1"
                onClick={() => setShowSubtypeModal(false)}
              >
                Cancel
              </Button>
              <Button
                className="flex-1 bg-secondary text-secondary-foreground"
                onClick={handleAddSubtype}
                disabled={addingSubtype}
              >
                {addingSubtype ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Adding...
                  </>
                ) : (
                  'Add Subtype'
                )}
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Add Exercise Modal */}
      {showExerciseModal && (
        <div className="fixed inset-0 bg-black/50 flex items-end z-50">
          <div className="bg-background w-full rounded-t-2xl p-6 space-y-4 animate-in slide-in-from-bottom">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-foreground">Add Exercise</h2>
              <button
                onClick={() => {
                  setShowExerciseModal(false);
                  setSelectedSubtypeId(null);
                }}
                className="p-2 rounded-lg hover:bg-muted"
              >
                <X className="h-5 w-5 text-muted-foreground" />
              </button>
            </div>

            <div className="space-y-3">
              <div>
                <label className="text-sm font-medium text-muted-foreground">Name</label>
                <input
                  value={exerciseName}
                  onChange={(e) => setExerciseName(e.target.value)}
                  className="w-full mt-1 h-12 px-4 rounded-xl border border-border bg-background"
                  placeholder="e.g. Push Up"
                />
              </div>
              <div>
                <label className="text-sm font-medium text-muted-foreground">Description (optional)</label>
                <input
                  value={exerciseDescription}
                  onChange={(e) => setExerciseDescription(e.target.value)}
                  className="w-full mt-1 h-12 px-4 rounded-xl border border-border bg-background"
                  placeholder="Short cue or note"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-sm font-medium text-muted-foreground">Sets</label>
                  <input
                    type="number"
                    min={1}
                    value={exerciseSets}
                    onChange={(e) => setExerciseSets(Math.max(1, Number(e.target.value || 1)))}
                    className="w-full mt-1 h-12 px-4 rounded-xl border border-border bg-background"
                  />
                </div>
                <div>
                  <label className="text-sm font-medium text-muted-foreground">Reps</label>
                  <input
                    type="number"
                    min={1}
                    value={exerciseReps}
                    onChange={(e) => setExerciseReps(Math.max(1, Number(e.target.value || 1)))}
                    className="w-full mt-1 h-12 px-4 rounded-xl border border-border bg-background"
                  />
                </div>
              </div>
            </div>

            <div className="flex gap-3 pt-2">
              <Button
                variant="outline"
                onClick={() => {
                  setShowExerciseModal(false);
                  setSelectedSubtypeId(null);
                }}
                className="flex-1 h-12 rounded-xl"
              >
                Cancel
              </Button>
              <Button
                onClick={handleAddExercise}
                disabled={addingExercise}
                className="flex-1 h-12 rounded-xl bg-secondary text-secondary-foreground"
              >
                {addingExercise ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    Adding...
                  </>
                ) : (
                  'Add Exercise'
                )}
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function SettingSection({
  icon: Icon,
  title,
  description,
  status = 'Active',
  children,
}: {
  icon: React.ElementType;
  title: string;
  description: string;
  status?: 'Active' | 'Planned';
  children: React.ReactNode;
}) {
  return (
    <section className="bg-card rounded-lg border shadow-sm overflow-hidden">
      <div className="flex flex-col gap-3 border-b p-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <div className="rounded-lg bg-secondary/10 p-2">
            <Icon className="h-5 w-5 text-secondary" />
          </div>
          <div>
            <h2 className="font-semibold text-foreground">{title}</h2>
            <p className="text-sm text-muted-foreground">{description}</p>
          </div>
        </div>
        <Badge
          variant={status === 'Active' ? 'secondary' : 'outline'}
          className="w-fit"
        >
          {status}
        </Badge>
      </div>
      <div className="grid gap-4 p-4 md:grid-cols-2">{children}</div>
    </section>
  );
}

function SettingsField({
  label,
  description,
  children,
}: {
  label: string;
  description?: string;
  children: React.ReactNode;
}) {
  return (
    <label className="space-y-2">
      <span className="text-sm font-medium text-foreground">{label}</span>
      {children}
      {description && <span className="block text-xs text-muted-foreground">{description}</span>}
    </label>
  );
}

function SettingsToggleRow({
  label,
  description,
  checked,
  onCheckedChange,
}: {
  label: string;
  description: string;
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
}) {
  return (
    <div className="flex min-h-16 items-center justify-between gap-4 rounded-lg border bg-background p-3">
      <div>
        <p className="text-sm font-medium text-foreground">{label}</p>
        <p className="text-xs text-muted-foreground">{description}</p>
      </div>
      <Switch checked={checked} onCheckedChange={onCheckedChange} />
    </div>
  );
}

function AdminSettings() {
  const { logout } = useAuth();
  const [showNotifications, setShowNotifications] = useState(false);
  const [settings, setSettings] = useState({
    gymName: 'FitTrack Fitness Center',
    contactEmail: 'admin@fittrack.local',
    contactPhone: '+91 98765 43210',
    openTime: '06:00',
    closeTime: '22:00',
    timezone: 'Asia/Kolkata',
    attendanceMode: 'qr',
    checkInWindow: '15',
    autoMarkAbsent: true,
    qrRefresh: '60',
    paymentReminders: true,
    renewalReminderDays: '7',
    defaultPlan: 'monthly',
    newMemberAlerts: true,
    trainerScheduleAlerts: true,
    overduePaymentAlerts: true,
    memberSelfSignup: true,
    requireAdminApproval: true,
    trainerCanAddMembers: true,
  });

  const updateSetting = (key: keyof typeof settings, value: string | boolean) => {
    setSettings((current) => ({ ...current, [key]: value }));
  };

  const resetSettings = () => {
    setSettings({
      gymName: 'FitTrack Fitness Center',
      contactEmail: 'admin@fittrack.local',
      contactPhone: '+91 98765 43210',
      openTime: '06:00',
      closeTime: '22:00',
      timezone: 'Asia/Kolkata',
      attendanceMode: 'qr',
      checkInWindow: '15',
      autoMarkAbsent: true,
      qrRefresh: '60',
      paymentReminders: true,
      renewalReminderDays: '7',
      defaultPlan: 'monthly',
      newMemberAlerts: true,
      trainerScheduleAlerts: true,
      overduePaymentAlerts: true,
      memberSelfSignup: true,
      requireAdminApproval: true,
      trainerCanAddMembers: true,
    });
    toast.info('Settings reset to recommended defaults');
  };

  const saveSettings = () => {
    toast.success('Settings saved locally. Connect a backend settings endpoint to persist these values.');
  };

  return (
    <div className="px-4 py-6 space-y-6">
      <NotificationsModal
        isOpen={showNotifications}
        onClose={() => setShowNotifications(false)}
      />

      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="text-muted-foreground text-sm">Admin Panel</p>
          <h1 className="text-2xl font-bold text-foreground">Gym Settings</h1>
          <p className="mt-1 max-w-2xl text-sm text-muted-foreground">
            Configure the rules admins use every day, and prepare the settings that should be persisted by upcoming backend endpoints.
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" className="rounded-lg" onClick={resetSettings}>
            <RotateCcw className="mr-2 h-4 w-4" />
            Reset
          </Button>
          <Button className="rounded-lg bg-secondary text-secondary-foreground" onClick={saveSettings}>
            <Save className="mr-2 h-4 w-4" />
            Save Settings
          </Button>
        </div>
      </div>

      <SettingSection
        icon={Building2}
        title="Gym Profile"
        description="Basic information used across member profiles, receipts, and notifications."
      >
        <SettingsField label="Gym name">
          <Input
            value={settings.gymName}
            onChange={(event) => updateSetting('gymName', event.target.value)}
          />
        </SettingsField>
        <SettingsField label="Timezone">
          <Select value={settings.timezone} onValueChange={(value) => updateSetting('timezone', value)}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="Asia/Kolkata">Asia/Kolkata</SelectItem>
              <SelectItem value="UTC">UTC</SelectItem>
              <SelectItem value="America/New_York">America/New_York</SelectItem>
              <SelectItem value="Europe/London">Europe/London</SelectItem>
            </SelectContent>
          </Select>
        </SettingsField>
        <SettingsField label="Contact email">
          <Input
            type="email"
            value={settings.contactEmail}
            onChange={(event) => updateSetting('contactEmail', event.target.value)}
          />
        </SettingsField>
        <SettingsField label="Contact phone">
          <Input
            value={settings.contactPhone}
            onChange={(event) => updateSetting('contactPhone', event.target.value)}
          />
        </SettingsField>
      </SettingSection>

      <SettingSection
        icon={Clock}
        title="Operating Hours"
        description="Controls the default gym availability shown to members and trainers."
        status="Planned"
      >
        <SettingsField label="Opening time">
          <Input
            type="time"
            value={settings.openTime}
            onChange={(event) => updateSetting('openTime', event.target.value)}
          />
        </SettingsField>
        <SettingsField label="Closing time">
          <Input
            type="time"
            value={settings.closeTime}
            onChange={(event) => updateSetting('closeTime', event.target.value)}
          />
        </SettingsField>
        <SettingsField label="Default plan cycle">
          <Select value={settings.defaultPlan} onValueChange={(value) => updateSetting('defaultPlan', value)}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="monthly">Monthly</SelectItem>
              <SelectItem value="quarterly">Quarterly</SelectItem>
              <SelectItem value="annual">Annual</SelectItem>
            </SelectContent>
          </Select>
        </SettingsField>
        <SettingsToggleRow
          label="Allow member self signup"
          description="New members can create their own account from signup."
          checked={settings.memberSelfSignup}
          onCheckedChange={(checked) => updateSetting('memberSelfSignup', checked)}
        />
      </SettingSection>

      <SettingSection
        icon={CheckCircle}
        title="Attendance Rules"
        description="QR and attendance behavior connected to the current attendance module."
      >
        <SettingsField label="Check-in mode">
          <Select value={settings.attendanceMode} onValueChange={(value) => updateSetting('attendanceMode', value)}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="qr">QR code only</SelectItem>
              <SelectItem value="manual">Manual only</SelectItem>
              <SelectItem value="both">QR and manual</SelectItem>
            </SelectContent>
          </Select>
        </SettingsField>
        <SettingsField label="Late check-in window" description="Minutes after opening before attendance is considered late.">
          <Input
            type="number"
            min="0"
            value={settings.checkInWindow}
            onChange={(event) => updateSetting('checkInWindow', event.target.value)}
          />
        </SettingsField>
        <SettingsField label="QR refresh interval" description="Seconds before the active QR code should rotate.">
          <Input
            type="number"
            min="15"
            value={settings.qrRefresh}
            onChange={(event) => updateSetting('qrRefresh', event.target.value)}
          />
        </SettingsField>
        <SettingsToggleRow
          label="Auto mark absent"
          description="Mark members absent when the attendance window closes."
          checked={settings.autoMarkAbsent}
          onCheckedChange={(checked) => updateSetting('autoMarkAbsent', checked)}
        />
      </SettingSection>

      <SettingSection
        icon={Receipt}
        title="Membership & Billing"
        description="Payment reminder defaults for memberships and renewals."
        status="Planned"
      >
        <SettingsToggleRow
          label="Payment reminders"
          description="Send reminders before plans expire or invoices become overdue."
          checked={settings.paymentReminders}
          onCheckedChange={(checked) => updateSetting('paymentReminders', checked)}
        />
        <SettingsField label="Renewal reminder" description="Days before membership expiry to notify members.">
          <Input
            type="number"
            min="1"
            value={settings.renewalReminderDays}
            onChange={(event) => updateSetting('renewalReminderDays', event.target.value)}
          />
        </SettingsField>
      </SettingSection>

      <SettingSection
        icon={MessageSquare}
        title="Notification Triggers"
        description="Choose which admin alerts should appear in the notification center."
      >
        <button
          onClick={() => setShowNotifications(true)}
          className="flex min-h-16 items-center justify-between rounded-lg border bg-background p-3 text-left transition-colors hover:bg-muted/60 md:col-span-2"
        >
          <div className="flex items-center gap-3">
            <Bell className="h-5 w-5 text-secondary" />
            <div>
              <p className="text-sm font-medium text-foreground">Open notification center</p>
              <p className="text-xs text-muted-foreground">Review system notifications already connected to the app.</p>
            </div>
          </div>
          <ChevronRight className="h-5 w-5 text-muted-foreground" />
        </button>
        <SettingsToggleRow
          label="New member alerts"
          description="Notify admins when a new member joins."
          checked={settings.newMemberAlerts}
          onCheckedChange={(checked) => updateSetting('newMemberAlerts', checked)}
        />
        <SettingsToggleRow
          label="Trainer schedule alerts"
          description="Notify admins about trainer schedule updates."
          checked={settings.trainerScheduleAlerts}
          onCheckedChange={(checked) => updateSetting('trainerScheduleAlerts', checked)}
        />
        <SettingsToggleRow
          label="Overdue payment alerts"
          description="Highlight unpaid or expired memberships."
          checked={settings.overduePaymentAlerts}
          onCheckedChange={(checked) => updateSetting('overduePaymentAlerts', checked)}
        />
      </SettingSection>

      <SettingSection
        icon={ShieldCheck}
        title="Access & Security"
        description="Admin approval and trainer permissions for user management."
        status="Planned"
      >
        <SettingsToggleRow
          label="Require admin approval"
          description="Keep new accounts pending until an admin approves them."
          checked={settings.requireAdminApproval}
          onCheckedChange={(checked) => updateSetting('requireAdminApproval', checked)}
        />
        <SettingsToggleRow
          label="Trainer can add members"
          description="Allow trainers to register members from their panel."
          checked={settings.trainerCanAddMembers}
          onCheckedChange={(checked) => updateSetting('trainerCanAddMembers', checked)}
        />
        <Button variant="outline" className="h-12 rounded-lg justify-start" onClick={logout}>
          <Lock className="mr-2 h-4 w-4" />
          Sign out admin session
        </Button>
        <div className="flex min-h-12 items-center gap-2 rounded-lg border bg-muted/40 px-3 text-sm text-muted-foreground">
          <CalendarDays className="h-4 w-4" />
          Audit log export is planned for backend implementation.
        </div>
      </SettingSection>
    </div>
  );
}

export default function AdminPanel() {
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
            <Route index element={<AdminDashboard />} />
            <Route path="attendance" element={<AdminAttendance />} />
            <Route path="qr-code" element={<AdminQRCodeManager />} />
            <Route path="users" element={<AdminUsers />} />
            <Route path="library" element={<AdminLibrary />} />
            <Route path="profile" element={<AdminProfile />} />
            <Route path="settings" element={<AdminSettings />} />
            <Route path="analytics" element={<AdminAnalytics />} />
            <Route path="*" element={<Navigate to="/admin" replace />} />
          </Routes>
        </div>
      </div>
    </>
  );
}
