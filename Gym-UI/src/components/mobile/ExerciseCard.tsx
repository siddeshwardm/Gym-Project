import React from 'react';
import { cn } from '@/lib/utils';
import { Check, ChevronRight } from 'lucide-react';
import type { AssignedExercise } from '@/types/gym';

interface ExerciseCardProps {
  exercise: AssignedExercise;
  onClick?: () => void;
  className?: string;
}

export function ExerciseCard({ exercise, onClick, className }: ExerciseCardProps) {
  const completedSets = exercise.completed_sets.length;
  const targetSets = exercise.default_sets;

  return (
    <button
      onClick={onClick}
      className={cn(
        "w-full bg-card rounded-xl p-4 text-left transition-all duration-200",
        "hover:shadow-md active:scale-[0.98]",
        exercise.is_completed && "bg-success/5 border border-success/20",
        className
      )}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3 flex-1 min-w-0">
          <div
            className={cn(
              "flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center",
              exercise.is_completed
                ? "bg-success text-success-foreground"
                : "bg-muted text-muted-foreground"
            )}
          >
            {exercise.is_completed ? (
              <Check className="h-5 w-5" />
            ) : (
              <span className="font-semibold text-sm">
                {completedSets}/{targetSets}
              </span>
            )}
          </div>
          <div className="min-w-0">
            <h4 className="font-medium text-foreground truncate">{exercise.exercise_name}</h4>
            <p className="text-sm text-muted-foreground">
              {exercise.default_sets} sets × {exercise.default_reps} reps
            </p>
          </div>
        </div>
        <ChevronRight className="h-5 w-5 text-muted-foreground flex-shrink-0 ml-2" />
      </div>

      {/* Mini progress */}
      <div className="mt-3 flex gap-1">
        {Array.from({ length: targetSets }).map((_, i) => (
          <div
            key={i}
            className={cn(
              "flex-1 h-1 rounded-full",
              i < completedSets ? "bg-success" : "bg-muted"
            )}
          />
        ))}
      </div>
    </button>
  );
}
