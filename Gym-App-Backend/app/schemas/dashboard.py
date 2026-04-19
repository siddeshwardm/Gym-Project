from typing import List, Dict, Any
from pydantic import BaseModel


class AdminDashboardResponse(BaseModel):
    total_members: int
    total_trainers: int
    today_attendance: int
    active_memberships: int
    membership_stats: Dict[str, int]
    recent_activities: List[Dict[str, Any]]


class TrainerDashboardResponse(BaseModel):
    assigned_members: List[Dict[str, Any]]
    member_progress: List[Dict[str, Any]]


class MemberDashboardResponse(BaseModel):
    progress_summary: Dict[str, Any]
    attendance_count: int
    membership_status: Dict[str, Any]