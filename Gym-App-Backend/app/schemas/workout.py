from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class WorkoutCreate(BaseModel):
    name: str
    sets: int
    reps: int
    weight: Optional[float] = None


class WorkoutUpdate(BaseModel):
    name: Optional[str] = None
    sets: Optional[int] = None
    reps: Optional[int] = None
    weight: Optional[float] = None


class WorkoutResponse(BaseModel):
    id: str
    name: str
    sets: int
    reps: int
    weight: Optional[float] = None
    created_by: str
    created_at: datetime


class WorkoutListResponse(BaseModel):
    workouts: List[WorkoutResponse]
    total: int