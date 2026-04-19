import React from 'react';
import { cn } from '@/lib/utils';
import { Avatar } from './Avatar';
import { ChevronRight, Calendar } from 'lucide-react';

interface Member {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  is_active: boolean;
  total_workouts: number;
  completed_workouts: number;
  last_attendance?: string;
}

interface MemberCardProps {
  member: Member;
  onClick?: () => void;
  className?: string;
}

export function MemberCard({ member, onClick, className }: MemberCardProps) {
  const progress =
    member.total_workouts > 0
      ? (member.completed_workouts / member.total_workouts) * 100
      : 0;

  return (
    <button
      onClick={onClick}
      className={cn(
        "w-full bg-card rounded-2xl p-4 text-left transition-all duration-200",
        "hover:shadow-lg active:scale-[0.98] shadow-md",
        className
      )}
    >
      <div className="flex items-center gap-3">
        <Avatar src={member.avatar} name={member.name} size="lg" online={member.is_active} />
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-foreground truncate">{member.name}</h3>
          <p className="text-sm text-muted-foreground truncate">{member.email}</p>
          <div className="flex items-center gap-1 text-xs text-muted-foreground mt-1">
            <Calendar className="h-3 w-3" />
            <span>{member.last_attendance || 'No attendance yet'}</span>
          </div>
        </div>
        <ChevronRight className="h-5 w-5 text-muted-foreground flex-shrink-0" />
      </div>

      {/* Progress */}
      <div className="mt-4">
        <div className="flex items-center justify-between text-sm mb-1.5">
          <span className="text-muted-foreground">Workouts</span>
          <span className="font-medium">
            {member.completed_workouts}/{member.total_workouts}
          </span>
        </div>
        <div className="h-2 bg-muted rounded-full overflow-hidden">
          <div
            className="h-full bg-primary rounded-full transition-all duration-300"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>
    </button>
  );
}
