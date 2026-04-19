from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class ExerciseProgressCreate(BaseModel):
    routine_id: str
    exercise_id: str
    sets: int
    reps: int
    weight: Optional[float] = None
    status: str  # completed, skipped, in_progress
    notes: Optional[str] = None


class ExerciseProgressUpdate(BaseModel):
    sets: Optional[int] = None
    reps: Optional[int] = None
    weight: Optional[float] = None
    status: Optional[str] = None
    notes: Optional[str] = None


class ExerciseProgressResponse(BaseModel):
    id: str
    member_id: str
    routine_id: str
    exercise_id: str
    exercise_name: str
    sets: int
    reps: int
    weight: Optional[float] = None
    status: str
    notes: Optional[str] = None
    timestamp: datetime


class ProgressListResponse(BaseModel):
    progress_logs: List[ExerciseProgressResponse]
    total: int
