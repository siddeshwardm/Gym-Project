import React from 'react';
import { cn } from '@/lib/utils';

interface CircularProgressProps {
  value: number;
  max?: number;
  size?: 'sm' | 'md' | 'lg';
  strokeWidth?: number;
  showValue?: boolean;
  label?: string;
  variant?: 'primary' | 'secondary' | 'accent' | 'success';
  className?: string;
}

const sizeMap = {
  sm: 60,
  md: 80,
  lg: 120,
};

const variantColors = {
  primary: 'stroke-primary',
  secondary: 'stroke-secondary',
  accent: 'stroke-accent',
  success: 'stroke-success',
};

export function CircularProgress({
  value,
  max = 100,
  size = 'md',
  strokeWidth = 8,
  showValue = true,
  label,
  variant = 'primary',
  className,
}: CircularProgressProps) {
  const dimension = sizeMap[size];
  const radius = (dimension - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const percentage = Math.min(Math.max((value / max) * 100, 0), 100);
  const offset = circumference - (percentage / 100) * circumference;

  return (
    <div className={cn("relative inline-flex flex-col items-center", className)}>
      <svg
        width={dimension}
        height={dimension}
        className="transform -rotate-90"
      >
        {/* Background circle */}
        <circle
          cx={dimension / 2}
          cy={dimension / 2}
          r={radius}
          fill="none"
          stroke="currentColor"
          strokeWidth={strokeWidth}
          className="text-muted/30"
        />
        {/* Progress circle */}
        <circle
          cx={dimension / 2}
          cy={dimension / 2}
          r={radius}
          fill="none"
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className={cn("transition-all duration-500 ease-out", variantColors[variant])}
        />
      </svg>
      {showValue && (
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-lg font-bold font-mono">{Math.round(percentage)}%</span>
        </div>
      )}
      {label && (
        <span className="mt-2 text-xs text-muted-foreground font-medium">{label}</span>
      )}
    </div>
  );
}
