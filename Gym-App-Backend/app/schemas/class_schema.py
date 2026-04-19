from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


# ==================== CLASS SCHEMAS ====================

class ClassCreateRequest(BaseModel):
    """Schema for trainer/admin to create a class"""
    name: str
    description: Optional[str] = None
    capacity: int
    scheduled_at: datetime
    duration: int  # minutes


class ClassUpdateRequest(BaseModel):
    """Schema for updating class details"""
    name: Optional[str] = None
    description: Optional[str] = None
    capacity: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    duration: Optional[int] = None
    status: Optional[str] = None  # scheduled, completed, cancelled


class ClassResponse(BaseModel):
    """Schema for returning class details"""
    class_id: str
    name: str
    description: Optional[str] = None

    trainer_id: str
    trainer_name: Optional[str] = None

    capacity: int
    booked_count: int
    available_slots: int

    scheduled_at: datetime
    duration: int

    status: str
    created_at: datetime


class ClassListResponse(BaseModel):
    """Schema for listing classes"""
    classes: List[ClassResponse]
    total: int