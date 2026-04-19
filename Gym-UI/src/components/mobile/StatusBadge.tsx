import React from 'react';
import { cn } from '@/lib/utils';

type Status = 'assigned' | 'in_progress' | 'completed' | 'pending' | 'active' | 'inactive';

interface StatusBadgeProps {
  status: Status;
  className?: string;
}

const statusConfig: Record<Status, { label: string; className: string }> = {
  assigned: {
    label: 'Assigned',
    className: 'bg-accent/20 text-accent-foreground',
  },
  in_progress: {
    label: 'In Progress',
    className: 'bg-warning/20 text-warning-foreground',
  },
  completed: {
    label: 'Completed',
    className: 'bg-success/20 text-success',
  },
  pending: {
    label: 'Pending',
    className: 'bg-muted text-muted-foreground',
  },
  active: {
    label: 'Active',
    className: 'bg-success/20 text-success',
  },
  inactive: {
    label: 'Inactive',
    className: 'bg-destructive/20 text-destructive',
  },
};

export function StatusBadge({ status, className }: StatusBadgeProps) {
  const config = statusConfig[status] || {
    label: status?.charAt(0).toUpperCase() + status?.slice(1) || 'Unknown',
    className: 'bg-muted text-muted-foreground',
  };

  return (
    <span
      className={cn(
        "inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium",
        config.className,
        className
      )}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current mr-1.5" />
      {config.label}
    </span>
  );
}
