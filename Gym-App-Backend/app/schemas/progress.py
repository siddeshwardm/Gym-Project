from typing import List
from pydantic import BaseModel
from datetime import datetime


class ProgressLogCreate(BaseModel):
    routine_id: str
    workout_id: str
    status: str


class ProgressLogResponse(BaseModel):
    id: str
    member_id: str
    routine_id: str
    workout_id: str
    status: str
    timestamp: datetime


class ProgressListResponse(BaseModel):
    progress_logs: List[ProgressLogResponse]
    total: int