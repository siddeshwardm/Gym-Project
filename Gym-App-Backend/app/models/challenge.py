from typing import List, Dict
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class Challenge(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    name: str
    description: str

    participants: List[PyObjectId] = []
    leaderboard: Dict[str, int] = {}

    start_date: datetime
    end_date: datetime

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}