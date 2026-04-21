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
import { adminService, type AdminDashboardResponse } from '@/api/adminService';
import { AdminQRCodeManager } from '@/components/admin/AdminQRCodeManager';
import { AdminAttendance } from '@/components/admin/AdminAttendance';
import { AdminEditProfile } from '@/components/admin/AdminEditProfile';
import { AdminChangePassword } from '@/components/admin/AdminChangePassword';
import { UserProfileView } from '@/components/admin/UserProfileView';
import { AdminAnalytics } from '@/components/admin/AdminAnalytics';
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

  useEffect(() => {
    const fetchData = async () => {
      try {
        const data = await adminService.getDashboard();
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

      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-3">
        <StatCard
          icon={Users}
          label="Total Members"
          value={dashboard?.total_members || 0}
          variant="primary"
        />
        <StatCard
          icon={UserCheck}
          label="Total Trainers"
          value={dashboard?.total_trainers || 0}
          variant="secondary"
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
            <Plus className="h-5 w-5 mr-2" />
            Add User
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
  const [activeTab, setActiveTab] = useState<'all' | 'trainer' | 'member'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [showCreateDialog, setShowCreateDialog] = useState(false);
  const [showEditDialog, setShowEditDialog] = useState(false);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [selectedUser, setSelectedUser] = useState<UserType | null>(null);

  useEffect(() => {
    fetchUsers();
  }, [activeTab]);

  const fetchUsers = async () => {
    setLoading(true);
    try {
      const role = activeTab === 'all' ? undefined : activeTab;
      const data = await adminService.getAllUsers(role);
      setUsers(data || []);
    } catch (error) {
      console.error('Failed to fetch users:', error);
    } finally {
      setLoading(false);
    }
  };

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
      toast.success('User deleted successfully');
      setShowDeleteDialog(false);
      setSelectedUser(null);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to delete user');
    }
  };

  const filteredUsers = Array.isArray(users) ? users.filter(u =>
    u.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    u.email?.toLowerCase().includes(searchQuery.toLowerCase())
  ) : [];

  return (
    <div className="px-4 py-6 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-foreground">Users</h1>
        <Button
          size="sm"
          className="rounded-xl bg-secondary text-secondary-foreground"
          onClick={() => setShowCreateDialog(true)}
        >
          <Plus className="h-4 w-4 mr-1" />
          Add
        </Button>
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
                className="bg-card rounded-xl p-4 flex items-center gap-3 shadow-sm"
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

      {/* Create User Dialog */}
      {showCreateDialog && (
        <CreateUserDialog
          onClose={() => setShowCreateDialog(false)}
          onSuccess={() => {
            fetchUsers();
            setShowCreateDialog(false);
          }}
        />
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
            fetchUsers();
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
        <Button size="sm" className="rounded-xl bg-secondary text-secondary-foreground">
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
                    <button
                      key={subtype.id}
                      className="w-full p-3 pl-12 text-left rounded-lg bg-muted/50 hover:bg-muted flex items-center justify-between"
                    >
                      <span className="text-sm text-foreground">{subtype.name}</span>
                      <span className="text-xs text-muted-foreground">
                        {subtype.exercises?.length || 0} exercises
                      </span>
                    </button>
                  )) || (
                    <p className="text-center text-muted-foreground text-sm py-2">
                      No subtypes
                    </p>
                  )}
                  <button className="w-full p-3 pl-12 text-left rounded-lg border-2 border-dashed border-border hover:border-secondary flex items-center gap-2 text-muted-foreground">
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
            <Button className="mt-4" variant="outline">
              <Plus className="h-4 w-4 mr-2" />
              Add Category
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}

function AdminSettings() {
  const { user, logout } = useAuth();
  const [showEditProfile, setShowEditProfile] = useState(false);
  const [showChangePassword, setShowChangePassword] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);

  const handleEditProfileSuccess = () => {
    setShowEditProfile(false);
    // Optionally refresh user data
    window.location.reload();
  };

  const handlePasswordChangeSuccess = () => {
    setShowChangePassword(false);
  };

  return (
    <div className="px-4 py-6 space-y-6">
      <div className="flex flex-col items-center text-center">
        <Avatar src={user?.avatar} name={user?.name || 'Admin'} size="xl" />
        <h1 className="text-2xl font-bold text-foreground mt-4">{user?.name}</h1>
        <p className="text-muted-foreground">{user?.email}</p>
        <span className="mt-2 px-3 py-1 rounded-full bg-secondary/10 text-secondary text-sm font-medium">
          Administrator
        </span>
      </div>

      <div className="space-y-3">
        <button
          onClick={() => setShowEditProfile(true)}
          className="w-full bg-card rounded-xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow"
        >
          <div className="flex items-center gap-3">
            <User className="h-5 w-5 text-muted-foreground" />
            <span className="font-medium text-foreground">Edit Profile</span>
          </div>
          <ChevronRight className="h-5 w-5 text-muted-foreground" />
        </button>

        <button
          onClick={() => setShowChangePassword(true)}
          className="w-full bg-card rounded-xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow"
        >
          <div className="flex items-center gap-3">
            <Lock className="h-5 w-5 text-muted-foreground" />
            <span className="font-medium text-foreground">Change Password</span>
          </div>
          <ChevronRight className="h-5 w-5 text-muted-foreground" />
        </button>

        <button
          onClick={() => {
            console.log('Admin Notifications button clicked!');
            setShowNotifications(true);
          }}
          className="w-full bg-card rounded-xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow"
        >
          <div className="flex items-center gap-3">
            <Bell className="h-5 w-5 text-muted-foreground" />
            <span className="font-medium text-foreground">Notifications</span>
          </div>
          <ChevronRight className="h-5 w-5 text-muted-foreground" />
        </button>

        <button
          className="w-full bg-card rounded-xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-shadow opacity-50 cursor-not-allowed"
          disabled
        >
          <div className="flex items-center gap-3">
            <Settings className="h-5 w-5 text-muted-foreground" />
            <span className="font-medium text-foreground">System Settings</span>
          </div>
          <span className="text-xs text-muted-foreground">Coming Soon</span>
        </button>
      </div>

      {/* Edit Profile Dialog */}
      {showEditProfile && (
        <AdminEditProfile
          onClose={() => setShowEditProfile(false)}
          onSuccess={handleEditProfileSuccess}
        />
      )}

      {/* Change Password Dialog */}
      {showChangePassword && (
        <AdminChangePassword
          onClose={() => setShowChangePassword(false)}
          onSuccess={handlePasswordChangeSuccess}
        />
      )}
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
            <Route path="settings" element={<AdminSettings />} />
            <Route path="analytics" element={<AdminAnalytics />} />
            <Route path="*" element={<Navigate to="/admin" replace />} />
          </Routes>
        </div>
      </div>
    </>
  );
}
