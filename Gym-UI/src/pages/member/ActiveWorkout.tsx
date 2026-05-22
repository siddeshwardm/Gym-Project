import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { attendanceService } from '@/api/attendanceService'; // Import attendanceService
import { Loader2, CheckCircle2 } from 'lucide-react';

// Mock API call for workout completion
const mockCompleteWorkoutApi = async (workoutId: string, feedback: string | null) => {
  return new Promise((resolve) => {
    setTimeout(() => {
      console.log(`Workout ${workoutId} completed with feedback: ${feedback}`);
      resolve({
        workout_id: workoutId,
        status: 'completed',
        completion_date: new Date().toISOString(),
        member_feedback: feedback,
      });
    }, 1000);
  });
};

interface LoggedSet {
  set_number: number;
  reps: number;
  weight: number;
  timestamp: string;
}

interface Exercise {
  id: string;
  name: string;
  sets: number;
  reps: number;
  completed_sets: LoggedSet[];
}

interface Workout {
  workout_id: string;
  category_name: string;
  subtype_name: string;
  status: string;
  exercises: Exercise[];
}

export default function ActiveWorkout() {
  const { workoutId } = useParams<{ workoutId: string }>();
  const navigate = useNavigate();
  const [workout, setWorkout] = useState<Workout | null>(null);
  const [loading, setLoading] = useState(false);
  const [memberFeedback, setMemberFeedback] = useState('');

  useEffect(() => {
    // In a real app, fetch workout details here using GET /member-workouts/{workout_id}
    // For now, mock it
    setWorkout({
      workout_id: workoutId || 'mock-workout-id',
      category_name: 'Legs',
      subtype_name: 'Quads',
      status: 'in_progress',
      exercises: [
        { id: 'ex1', name: 'Squats', sets: 3, reps: 10, completed_sets: [] },
        { id: 'ex2', name: 'Leg Press', sets: 3, reps: 12, completed_sets: [] },
      ],
    });
  }, [workoutId]);

  const completeWorkout = async () => {
    setLoading(true);
    try {
      // 1. Check if user has already checked in today
      let isCheckedInToday = false;
      try {
        const todayStatus = await attendanceService.getTodayStatus();
        isCheckedInToday = todayStatus.isCheckedIn;
      } catch (error) {
        console.warn("Could not retrieve status, attempting implicit check-in anyway.");
      }

      // 2. If not checked in, perform implicit check-in
      if (!isCheckedInToday) {
        try {
          await attendanceService.checkIn();
          toast.success("Implicit Check-in Successful. Your attendance has been recorded.");
        } catch (error) {
          console.error("Implicit check-in failed:", error);
          toast.error("Implicit Check-in Failed. Please check in manually.");
        }
      }

      // 3. Complete the workout itself (replace with actual API call: PUT /member-workouts/{workout_id}/complete)
      await mockCompleteWorkoutApi(workoutId || '', memberFeedback); 
      toast.success("Workout Completed! Great job!");
      navigate('/member/workouts'); // Redirect back to member workouts list
    } catch (error) {
      console.error('Error completing workout:', error);
      toast.error("Workout Completion Failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  if (!workout) {
    return <div className="container mx-auto p-6">Loading workout...</div>;
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      <h1 className="text-3xl font-bold">{workout.category_name} → {workout.subtype_name}</h1>
      <p className="text-muted-foreground">Status: {workout.status}</p>

      <div className="space-y-4">
        {workout.exercises.map((exercise) => (
          <div key={exercise.id} className="border rounded-md p-4">
            <h3 className="text-xl font-semibold">{exercise.name}</h3>
            <p>Sets: {exercise.sets}, Reps: {exercise.reps}</p>
            {/* Log set buttons and completed sets would go here */}
          </div>
        ))}
      </div>

      <div className="mt-6">
        <label htmlFor="feedback" className="block text-sm font-medium text-foreground mb-2">
          Member Feedback (Optional)
        </label>
        <textarea
          id="feedback"
          className="w-full p-2 border rounded-md bg-card text-foreground"
          rows={3}
          value={memberFeedback}
          onChange={(e) => setMemberFeedback(e.target.value)}
          placeholder="How was your workout today?"
        ></textarea>
      </div>

      <Button
        onClick={completeWorkout}
        disabled={loading}
        className="w-full h-12 rounded-xl font-semibold text-base"
      >
        {loading ? (
          <>
            <Loader2 className="mr-2 h-5 w-5 animate-spin" />
            Completing...
          </>
        ) : (
          <>
            <CheckCircle2 className="mr-2 h-5 w-5" />
            Complete Workout
          </>
        )}
      </Button>
    </div>
  );
}
