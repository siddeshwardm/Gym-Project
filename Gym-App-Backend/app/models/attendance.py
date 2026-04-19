from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class Attendance(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    member_id: PyObjectId
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}