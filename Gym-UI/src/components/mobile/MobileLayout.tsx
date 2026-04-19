import React from 'react';
import { cn } from '@/lib/utils';

interface MobileLayoutProps {
  children: React.ReactNode;
  className?: string;
  header?: React.ReactNode;
  footer?: React.ReactNode;
}

export function MobileLayout({ children, className, header, footer }: MobileLayoutProps) {
  return (
    <div className="min-h-screen w-full max-w-md mx-auto bg-background flex flex-col safe-top safe-bottom">
      {header && (
        <header className="sticky top-0 z-50 bg-background/80 backdrop-blur-lg border-b border-border">
          {header}
        </header>
      )}
      <main className={cn("flex-1 overflow-y-auto no-scrollbar", className)}>
        {children}
      </main>
      {footer && (
        <footer className="sticky bottom-0 z-50 bg-card border-t border-border safe-bottom">
          {footer}
        </footer>
      )}
    </div>
  );
}
