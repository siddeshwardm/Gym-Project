from typing import Optional, List, Union
from pydantic import BaseModel, Field
from datetime import datetime, date


# ==================== COMPLETED SET SCHEMAS ====================

class CompletedSetResponse(BaseModel):
    set_number: int
    actual_reps: int
    actual_weight: Optional[float] = None
    completed_at: datetime


class CompletedSetCreate(BaseModel):
    """
    Schema for logging completed sets.

    Supports two modes:
    1. Single set: {"actual_reps": 10, "actual_weight": 25}
       - Auto-increments to next set number
    2. Bulk sets: {"actual_reps": [10, 12, 10], "actual_weight": 25}
       - Creates multiple sets with sequential numbers
       - All sets use the same weight (if provided)
    """
    actual_reps: Union[int, List[int]]
    actual_weight: Optional[float] = None


# ==================== EXERCISE SCHEMAS ====================

class AssignedExerciseResponse(BaseModel):
    exercise_id: str
    exercise_name: str
    description: Optional[str] = None
    default_sets: int
    default_reps: int
    default_weight: Optional[float] = None
    completed_sets: List[CompletedSetResponse] = []
    is_completed: bool
    status: str
    notes: Optional[str] = None


class ExerciseUpdateRequest(BaseModel):
    is_completed: Optional[bool] = None
    notes: Optional[str] = None
    status: Optional[str] = None


# ==================== WORKOUT ASSIGNMENT SCHEMAS ====================

class WorkoutAssignRequest(BaseModel):
    """Schema for trainer/admin to assign workout to member"""
    member_id: str
    target_date: date
    category_id: str
    subtype_id: str
    trainer_notes: Optional[str] = None


class WorkoutSelfAssignRequest(BaseModel):
    """Schema for member to self-assign workout"""
    target_date: date
    category_id: str
    subtype_id: str


class MemberWorkoutResponse(BaseModel):
    workout_id: str
    member_id: str
    member_name: Optional[str] = None
    assigned_by: str
    assigned_by_name: Optional[str] = None
    assignment_type: str
    assigned_date: datetime
    target_date: datetime
    category_id: str
    category_name: str
    subtype_id: str
    subtype_name: str
    exercises: List[AssignedExerciseResponse]
    status: str
    completion_date: Optional[datetime] = None
    trainer_notes: Optional[str] = None
    member_feedback: Optional[str] = None


class WorkoutListResponse(BaseModel):
    workouts: List[MemberWorkoutResponse]
    total: int


class WorkoutUpdateRequest(BaseModel):
    """Schema for updating workout assignment"""
    target_date: Optional[date] = None
    trainer_notes: Optional[str] = None


class WorkoutCompleteRequest(BaseModel):
    """Schema for completing workout"""
    member_feedback: Optional[str] = None


class WorkoutStatusUpdateRequest(BaseModel):
    """Schema for updating workout status"""
    status: str  # assigned, in_progress, completed


# ==================== WEEKLY OVERVIEW SCHEMAS ====================

class WorkoutSummary(BaseModel):
    workout_id: str
    category_name: str
    subtype_name: str
    status: str
    assignment_type: str
    exercise_count: int
    completed_exercises: int
    completion_date: Optional[datetime] = None


class DailyWorkout(BaseModel):
    date: str
    workouts: List[WorkoutSummary]


class WeeklySummary(BaseModel):
    total_assigned: int
    completed: int
    in_progress: int
    pending: int


class WeeklyOverviewResponse(BaseModel):
    week_start: str
    week_end: str
    member_id: str
    member_name: str
    summary: WeeklySummary
    daily_workouts: List[DailyWorkout]


# ==================== TODAY'S WORKOUT SCHEMAS ====================

class TodayWorkoutResponse(BaseModel):
    date: str
    member_id: str
    member_name: str
    workouts: List[MemberWorkoutResponse]
    has_workouts: bool
    suggestion: Optional[str] = None


# ==================== PENDING WORKOUTS SCHEMAS ====================

class PendingWorkoutSummary(BaseModel):
    workout_id: str
    target_date: date
    days_overdue: Optional[int] = None
    days_until: Optional[int] = None
    category_name: str
    subtype_name: str
    status: str
    assignment_type: str
    exercise_count: Optional[int] = None
    completed_exercises: Optional[int] = None


class PendingWorkoutsResponse(BaseModel):
    member_id: str
    member_name: str
    overdue_workouts: List[PendingWorkoutSummary]
    today_workouts: List[PendingWorkoutSummary]
    upcoming_workouts: List[PendingWorkoutSummary]
    in_progress_workouts: List[PendingWorkoutSummary]


# ==================== CALENDAR SCHEMAS ====================

class StatusSummary(BaseModel):
    completed: int
    in_progress: int
    assigned: int


class CalendarDay(BaseModel):
    date: str
    workout_count: int
    status_summary: Optional[StatusSummary] = None
    workouts_summary: List[str]


class MonthlyStats(BaseModel):
    total_workouts: int
    completed: int
    in_progress: int
    pending: int
    rest_days: int


class CalendarResponse(BaseModel):
    month: str
    member_id: str
    member_name: str
    calendar: List[CalendarDay]
    monthly_stats: MonthlyStats


# ==================== RECOMMENDATIONS SCHEMAS ====================

class WorkoutAnalysis(BaseModel):
    last_7_days_completed: List[str]
    not_trained_categories: List[str]
    most_trained_category: Optional[str] = None
    least_trained_category: Optional[str] = None


class Recommendation(BaseModel):
    category_name: str
    subtype_name: str
    reason: str
    last_trained: Optional[str] = None
    days_since: Optional[int] = None


class RecommendationsResponse(BaseModel):
    member_id: str
    member_name: str
    analysis: WorkoutAnalysis
    recommendations: List[Recommendation]
    rest_day_recommendation: bool
    message: str


# ==================== HISTORY & STATS SCHEMAS ====================

class WorkoutHistoryResponse(BaseModel):
    workouts: List[MemberWorkoutResponse]
    total: int
    limit: int
    offset: int


class WorkoutStatsResponse(BaseModel):
    member_id: str
    member_name: str
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    total_workouts: int
    completed_workouts: int
    in_progress: int
    assigned: int
    total_exercises_completed: int
    average_sets_per_workout: float
    most_trained_category: Optional[str] = None
    least_trained_category: Optional[str] = None
    workout_streak: int
    category_breakdown: dict  # {category_name: count}
