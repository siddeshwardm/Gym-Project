import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Dumbbell, History, LayoutDashboard, ClipboardList, User, QrCode } from 'lucide-react';
import { Button } from '@/components/ui/button'; // Assuming shadcn/ui button

interface SidebarMenuButtonProps {
  to: string;
  icon: React.ReactNode;
  label: string;
  isActive?: boolean;
}

const SidebarMenuButton: React.FC<SidebarMenuButtonProps> = ({ to, icon, label, isActive }) => {
  return (
    <Link to={to} className="w-full">
      <Button
        variant={isActive ? "secondary" : "ghost"}
        className="w-full justify-start gap-2"
      >
        {icon}
        <span>{label}</span>
      </Button>
    </Link>
  );
};

export const Sidebar = () => {
  const location = useLocation();
  const currentPath = location.pathname;

  return (
    <aside className="w-64 min-h-screen border-r p-4 space-y-4">
      <div className="flex items-center gap-2 mb-6">
        <Dumbbell className="h-6 w-6 text-primary" />
        <span className="text-lg font-bold">FitTrack</span>
      </div>
      <nav className="space-y-2">
        <SidebarMenuButton 
          to="/member" 
          icon={<LayoutDashboard className="h-5 w-5" />} 
          label="Dashboard" 
          isActive={currentPath === '/member'} 
        />
        <SidebarMenuButton 
          to="/member/workouts" 
          icon={<Dumbbell className="h-5 w-5" />} 
          label="Workouts" 
          isActive={currentPath.startsWith('/member/workouts')} 
        />
        <SidebarMenuButton 
          to="/member/membership" 
          icon={<ClipboardList className="h-5 w-5" />} 
          label="Plans" 
          isActive={currentPath === '/member/membership'} 
        />
        <SidebarMenuButton 
          to="/member/profile" 
          icon={<User className="h-5 w-5" />} 
          label="Profile" 
          isActive={currentPath === '/member/profile'} 
        />
        <SidebarMenuButton 
          to="/member/checkin" 
          icon={<QrCode className="h-5 w-5" />} 
          label="Check-In" 
          isActive={currentPath === '/member/checkin'} 
        />
      </nav>
    </aside>
  );
};