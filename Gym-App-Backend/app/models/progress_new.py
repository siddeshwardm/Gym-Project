from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class ExerciseProgress(BaseModel):
    """Progress tracking for individual exercises"""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    member_id: PyObjectId
    routine_id: PyObjectId
    exercise_id: PyObjectId
    exercise_name: str
    sets: int  # Member updated
    reps: int  # Member updated
    weight: Optional[float] = None  # Member updated
    status: str  # completed, skipped, in_progress
    notes: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
