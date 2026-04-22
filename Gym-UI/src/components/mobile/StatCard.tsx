import React from 'react';
import { cn } from '@/lib/utils';
import type { LucideIcon } from 'lucide-react';

interface StatCardProps {
  icon: LucideIcon;
  label: string;
  value: string | number;
  trend?: {
    value: number;
    isPositive: boolean;
  };
  variant?: 'default' | 'primary' | 'secondary' | 'accent' | 'success' | 'warning';
  className?: string;
  showBadge?: boolean;
}

const variantStyles = {
  default: 'bg-card',
  primary: 'bg-primary/10',
  secondary: 'bg-secondary/10',
  accent: 'bg-accent/20',
  success: 'bg-success/10',
  warning: 'bg-warning/10',
};

const iconStyles = {
  default: 'text-foreground bg-muted',
  primary: 'text-primary bg-primary/20',
  secondary: 'text-secondary bg-secondary/20',
  accent: 'text-accent-foreground bg-accent/30',
  success: 'text-success bg-success/20',
  warning: 'text-warning-foreground bg-warning/20',
};

export function StatCard({
  icon: Icon,
  label,
  value,
  trend,
  variant = 'default',
  className,
  showBadge = false,
}: StatCardProps) {
  return (
    <div
      className={cn(
        "rounded-2xl p-4 shadow-md transition-all duration-200 hover:shadow-lg relative",
        variantStyles[variant],
        className
      )}
    >
      {showBadge && (
        <div className="absolute -top-2 -right-2">
          <div className="relative">
            <div className="absolute inset-0 bg-red-400 rounded-full animate-ping opacity-75" />
            <div className="relative w-4 h-4 bg-red-500 rounded-full flex items-center justify-center">
              <span className="w-1 h-1 bg-white rounded-full" />
            </div>
          </div>
        </div>
      )}
      <div className="flex items-start justify-between">
        <div
          className={cn(
            "p-2.5 rounded-xl",
            iconStyles[variant]
          )}
        >
          <Icon className="h-5 w-5" />
        </div>
        {trend && (
          <span
            className={cn(
              "text-xs font-medium px-2 py-1 rounded-full",
              trend.isPositive
                ? "text-success bg-success/10"
                : "text-destructive bg-destructive/10"
            )}
          >
            {trend.isPositive ? '+' : ''}{trend.value}%
          </span>
        )}
      </div>
      <div className="mt-4">
        <p className="text-2xl font-bold font-mono">{value}</p>
        <p className="text-sm text-muted-foreground mt-1">{label}</p>
      </div>
    </div>
  );
}
