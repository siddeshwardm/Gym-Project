import React from 'react';
import { Link } from 'react-router-dom';
import { Dumbbell, History, MapPin, LayoutDashboard } from 'lucide-react';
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
  // In a real app, you'd use useLocation to determine isActive
  const currentPath = window.location.pathname; // Simplified for example

  return (
    <aside className="w-64 min-h-screen border-r p-4 space-y-4">
      <div className="flex items-center gap-2 mb-6">
        <Dumbbell className="h-6 w-6 text-primary" />
        <span className="text-lg font-bold">FitTrack</span>
      </div>
      <nav className="space-y-2">
        <SidebarMenuButton 
          to="/dashboard" 
          icon={<LayoutDashboard className="h-5 w-5" />} 
          label="Dashboard" 
          isActive={currentPath === '/dashboard'} 
        />
        {/* Existing My Workouts link */}
        <SidebarMenuButton 
          to="/workouts" 
          icon={<Dumbbell className="h-5 w-5" />} 
          label="My Workouts" 
          isActive={currentPath.startsWith('/workouts')} 
        />
        {/* New Attendance History Link */}
        <SidebarMenuButton 
          to="/attendance" 
          icon={<History className="h-5 w-5" />} 
          label="Attendance History" 
          isActive={currentPath === '/attendance'} 
        />
      </nav>
    </aside>
  );
};