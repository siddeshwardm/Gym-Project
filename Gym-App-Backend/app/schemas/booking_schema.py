from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


# ==================== BOOKING SCHEMAS ====================

class BookingCreateRequest(BaseModel):
    """Schema for booking a class"""
    class_id: str


class BookingResponse(BaseModel):
    """Schema for booking response"""
    booking_id: str
    class_id: str
    member_id: str

    booking_status: str  # confirmed, cancelled, waitlisted

    booked_at: datetime
    cancelled_at: Optional[datetime] = None


class MyBookingsResponse(BaseModel):
    """Schema for member bookings"""
    bookings: List[BookingResponse]
    total: int


class BookingCancelRequest(BaseModel):
    """Schema for cancelling a booking"""
    reason: Optional[str] = None