from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class ProgressLog(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    member_id: PyObjectId
    routine_id: PyObjectId
    workout_id: PyObjectId
    status: str  # completed, skipped, in_progress
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}