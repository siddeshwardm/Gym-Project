from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class TrainerAvailability(BaseModel):
    """Model for trainer working hours and availability"""

    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    trainer_id: PyObjectId

    day_of_week: str  # Monday, Tuesday, etc.

    start_time: str  # "09:00"
    end_time: str    # "17:00"

    is_available: bool = True

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}