from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class Class(BaseModel):
    """Model for group fitness classes (Yoga, HIIT, etc.)"""

    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    name: str
    description: Optional[str] = None

    trainer_id: PyObjectId
    trainer_name: Optional[str] = None  # denormalized for quick access

    capacity: int
    booked_members: List[PyObjectId] = []

    scheduled_at: datetime
    duration: int  # in minutes

    status: str = "scheduled"  # scheduled, completed, cancelled

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}