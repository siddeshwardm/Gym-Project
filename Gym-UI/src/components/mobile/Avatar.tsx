import React from 'react';
import { cn } from '@/lib/utils';
import { Avatar as ShadcnAvatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';

interface AvatarProps {
  src?: string;
  name: string;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  online?: boolean;
  className?: string;
}

const sizeClasses = {
  sm: 'h-8 w-8',
  md: 'h-10 w-10',
  lg: 'h-14 w-14',
  xl: 'h-20 w-20',
};

const onlineSizeClasses = {
  sm: 'h-2 w-2 bottom-0 right-0',
  md: 'h-2.5 w-2.5 bottom-0 right-0',
  lg: 'h-3 w-3 bottom-0.5 right-0.5',
  xl: 'h-4 w-4 bottom-1 right-1',
};

export function Avatar({ src, name, size = 'md', online, className }: AvatarProps) {
  const initials = name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);

  return (
    <div className={cn("relative inline-block", className)}>
      <ShadcnAvatar className={cn(sizeClasses[size], "ring-2 ring-background")}>
        <AvatarImage src={src} alt={name} />
        <AvatarFallback className="bg-gradient-to-br from-primary to-secondary text-primary-foreground font-semibold">
          {initials}
        </AvatarFallback>
      </ShadcnAvatar>
      {online !== undefined && (
        <span
          className={cn(
            "absolute rounded-full border-2 border-background",
            online ? "bg-success" : "bg-muted",
            onlineSizeClasses[size]
          )}
        />
      )}
    </div>
  );
}
