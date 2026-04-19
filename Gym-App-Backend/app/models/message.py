from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class Message(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    sender_id: PyObjectId
    receiver_id: PyObjectId

    content: str

    is_read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}