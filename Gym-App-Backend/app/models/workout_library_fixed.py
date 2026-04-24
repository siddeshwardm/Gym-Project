from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class Exercise(BaseModel):
    """Exercise model under a subtype"""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    name: str
    description: Optional[str] = None
    default_sets: int = 2
    default_reps: int = 20
    media_url: Optional[str] = None  # Cloudinary video/image URL
    thumbnail_url: Optional[str] = None  # Video thumbnail or image
    muscle_groups: List[str] = Field(default_factory=list)
    equipment: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class Subtype(BaseModel):
    """Subtype model under a category"""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    name: str
    exercises: List[Exercise] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class WorkoutCategory(BaseModel):
    """Main workout category (e.g., Chest, Back, Legs)"""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    name: str
    description: Optional[str] = None
    subtypes: List[Subtype] = Field(default_factory=list)
    created_by: PyObjectId  # admin who created this category
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

