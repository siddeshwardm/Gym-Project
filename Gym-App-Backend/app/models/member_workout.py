from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class CompletedSet(BaseModel):
    """Model for a completed set by member"""
    set_number: int
    actual_reps: int
    actual_weight: Optional[float] = None
    completed_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class AssignedExercise(BaseModel):
    """Model for an exercise assigned to a member"""
    exercise_id: PyObjectId
    exercise_name: str
    description: Optional[str] = None
    default_sets: int = 2
    default_reps: int = 20
    default_weight: Optional[float] = None
    completed_sets: List[CompletedSet] = []
    is_completed: bool = False
    status: str = "not_started"
    notes: Optional[str] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class MemberWorkout(BaseModel):
    """Model for workout assigned to or selected by a member"""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    member_id: PyObjectId
    assigned_by: PyObjectId  # can be trainer, admin, or the member themselves
    assignment_type: str  # "trainer_assigned" or "self_selected"
    assigned_date: datetime = Field(default_factory=datetime.utcnow)
    target_date: datetime  # the date for which this workout is scheduled
    category_id: PyObjectId
    category_name: str  # denormalized for quick access
    subtype_id: PyObjectId
    subtype_name: str  # denormalized for quick access
    exercises: List[AssignedExercise] = []
    status: str = "assigned"  # assigned, in_progress, completed
    completion_date: Optional[datetime] = None
    trainer_notes: Optional[str] = None  # notes from trainer when assigning
    member_feedback: Optional[str] = None  # overall feedback from member

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
