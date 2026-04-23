import React from 'react';
import { cn } from '@/lib/utils';
import { StatusBadge } from './StatusBadge';
import { Calendar, ChevronRight, Dumbbell } from 'lucide-react';
import type { MemberWorkout } from '@/types/gym';

interface WorkoutCardProps {
  workout: MemberWorkout;
  onClick?: () => void;
  className?: string;
}

export function WorkoutCard({ workout, onClick, className }: WorkoutCardProps) {
  const exercises = workout.exercises || [];
  const completedExercises = exercises.filter((e) => e.is_completed).length;
  const totalExercises = exercises.length;
  const progress = totalExercises > 0 ? (completedExercises / totalExercises) * 100 : 0;
  const categoryLabel = workout.category || workout.category_name || 'Workout';
  const subtypeLabel = workout.subtype || workout.subtype_name || 'Routine';

  return (
    <button
      onClick={onClick}
      className={cn(
        "w-full bg-card rounded-2xl p-4 shadow-md text-left transition-all duration-200",
        "hover:shadow-lg active:scale-[0.98]",
        className
      )}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-primary/10">
            <Dumbbell className="h-5 w-5 text-primary" />
          </div>
          <div>
            <h3 className="font-semibold text-foreground">{categoryLabel}</h3>
            <p className="text-sm text-muted-foreground">{subtypeLabel}</p>
          </div>
        </div>
        <ChevronRight className="h-5 w-5 text-muted-foreground" />
      </div>

      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <StatusBadge status={workout.status} />
          <div className="flex items-center gap-1.5 text-sm text-muted-foreground">
            <Calendar className="h-4 w-4" />
            <span>{new Date(workout.target_date).toLocaleDateString()}</span>
          </div>
        </div>
        <span className="text-sm font-medium text-muted-foreground">
          {completedExercises}/{totalExercises}
        </span>
      </div>

      {/* Progress bar */}
      <div className="mt-3 h-1.5 bg-muted rounded-full overflow-hidden">
        <div
          className="h-full bg-primary rounded-full transition-all duration-300"
          style={{ width: `${progress}%` }}
        />
      </div>
    </button>
  );
}
