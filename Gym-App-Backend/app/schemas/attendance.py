from pydantic import BaseModel
from datetime import datetime
from typing import List


class AttendanceLog(BaseModel):
    member_id: str


class AttendanceResponse(BaseModel):
    id: str
    member_id: str
    timestamp: datetime


class AttendanceListResponse(BaseModel):
    attendances: List[AttendanceResponse]
    total: int