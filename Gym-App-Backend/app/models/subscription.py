from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class Subscription(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    member_id: PyObjectId
    tier: str
    status: str  # active, cancelled

    start_date: datetime
    end_date: datetime

    auto_renew: bool = True

    cancelled_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}