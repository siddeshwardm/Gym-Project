from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class ClassBooking(BaseModel):
    """Model for class bookings by members"""

    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    class_id: PyObjectId
    member_id: PyObjectId

    booking_status: str = "confirmed"  # confirmed, cancelled, waitlisted

    booked_at: datetime = Field(default_factory=datetime.utcnow)
    cancelled_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}