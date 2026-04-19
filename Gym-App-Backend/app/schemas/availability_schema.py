from typing import Optional, List
from pydantic import BaseModel


# ==================== AVAILABILITY SCHEMAS ====================

class AvailabilityCreateRequest(BaseModel):
    """Schema for trainer to set availability"""
    day_of_week: str  # Monday, Tuesday, etc.
    start_time: str   # "09:00"
    end_time: str     # "17:00"


class AvailabilityUpdateRequest(BaseModel):
    """Schema for updating availability"""
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    is_available: Optional[bool] = None


class AvailabilityResponse(BaseModel):
    """Schema for returning availability"""
    availability_id: str
    trainer_id: str

    day_of_week: str
    start_time: str
    end_time: str

    is_available: bool


class TrainerAvailabilityResponse(BaseModel):
    """Schema for full trainer schedule"""
    trainer_id: str
    availability: List[AvailabilityResponse]