import React from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import {
  Home,
  Users,
  Zap,
  Shield,
  Settings,
  LogOut,
  User,
  Menu,
  QrCode,
} from 'lucide-react';

interface NavItem {
  label: string;
  href: string;
  icon: React.ReactNode;
}

export function RoleBasedNavigation() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const memberNav: NavItem[] = [
    { label: 'Dashboard', href: '/member', icon: <Home className="w-4 h-4" /> },
    { label: 'Workouts', href: '/member/workouts', icon: <Zap className="w-4 h-4" /> },
    { label: 'Plans', href: '/member/membership', icon: <User className="w-4 h-4" /> },
    { label: 'Profile', href: '/member/profile', icon: <User className="w-4 h-4" /> },
    { label: 'Check-In', href: '/member/checkin', icon: <QrCode className="w-4 h-4" /> },
  ];

  const trainerNav: NavItem[] = [
    { label: 'Dashboard', href: '/trainer', icon: <Home className="w-4 h-4" /> },
    { label: 'My Members', href: '/trainer/members', icon: <Users className="w-4 h-4" /> },
    { label: 'Assign Workouts', href: '/trainer/assign', icon: <Zap className="w-4 h-4" /> },
    { label: 'Profile', href: '/trainer/profile', icon: <User className="w-4 h-4" /> },
    { label: 'Check-In', href: '/trainer/checkin', icon: <QrCode className="w-4 h-4" /> },
  ];

  const adminNav: NavItem[] = [
    { label: 'Dashboard', href: '/admin', icon: <Home className="w-4 h-4" /> },
    { label: 'Users', href: '/admin/users', icon: <Users className="w-4 h-4" /> },
    { label: 'Profile', href: '/admin/profile', icon: <User className="w-4 h-4" /> },
    { label: 'Gym Settings', href: '/admin/settings', icon: <Settings className="w-4 h-4" /> },
    { label: 'Analytics', href: '/admin/analytics', icon: <Shield className="w-4 h-4" /> },
  ];

  const getNavItems = (): NavItem[] => {
    switch (user?.role) {
      case 'member':
        return memberNav;
      case 'trainer':
        return trainerNav;
      case 'admin':
        return adminNav;
      default:
        return [];
    }
  };

  const navItems = getNavItems();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (!user) return null;

  return (
    <nav className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="flex h-16 items-center justify-between px-4 md:px-6">
        {/* Logo */}
        <div className="flex items-center gap-2 font-bold text-lg">
          <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center text-primary-foreground">
            FT
          </div>
          <span>FitTrack</span>
        </div>

        {/* Desktop Navigation */}
        <div className="hidden md:flex items-center gap-1">
          {navItems.map((item) => (
            <Button
              key={item.href}
              variant="ghost"
              size="sm"
              onClick={() => navigate(item.href)}
              className="gap-2"
            >
              {item.icon}
              <span>{item.label}</span>
            </Button>
          ))}
        </div>

        {/* User Menu */}
        <div className="flex items-center gap-4">
          {/* Role Badge */}
          <div className="hidden sm:flex items-center gap-2">
            <span className="text-sm text-muted-foreground">
              {user.name}
            </span>
            <span className="px-2 py-1 rounded-full text-xs font-semibold bg-primary/20 text-primary capitalize">
              {user.role}
            </span>
          </div>

          {/* Mobile Menu */}
          <div className="md:hidden">
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon">
                  <Menu className="w-5 h-5" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <DropdownMenuLabel>{user.name}</DropdownMenuLabel>
                <DropdownMenuLabel className="text-xs text-muted-foreground font-normal capitalize">
                  {user.role}
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                {navItems.map((item) => (
                  <DropdownMenuItem key={item.href} onClick={() => navigate(item.href)}>
                    <span className="flex items-center gap-2">
                      {item.icon}
                      {item.label}
                    </span>
                  </DropdownMenuItem>
                ))}
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={handleLogout} className="text-destructive">
                  <LogOut className="w-4 h-4 mr-2" />
                  Logout
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>

          {/* Desktop Logout */}
          <div className="hidden md:block">
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon">
                  <User className="w-5 h-5" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                <DropdownMenuLabel>{user.name}</DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={() => navigate(`/${user.role}/profile`)}>
                  <User className="w-4 h-4 mr-2" />
                  Profile
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={handleLogout} className="text-destructive">
                  <LogOut className="w-4 h-4 mr-2" />
                  Logout
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </div>
    </nav>
  );
}
