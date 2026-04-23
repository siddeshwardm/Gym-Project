from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class AdminDashboardResponse(BaseModel):
    total_members: int
    total_trainers: int
    today_attendance: int
    active_memberships: int
    membership_stats: Dict[str, int]
    recent_activities: List[Dict[str, Any]]


class TrainerDashboardResponse(BaseModel):
    trainer_name: str = ""
    total_assigned_members: int = 0
    total_assigned_workouts: int = 0
    pending_workouts: int = 0
    completed_workouts: int = 0
    today_scheduled_workouts: int = 0
    completion_rate: float = 0.0
    assigned_members: List[Dict[str, Any]] = []
    member_progress: List[Dict[str, Any]] = []


class MemberDashboardResponse(BaseModel):
    member_name: str
    total_workouts: int
    completed_workouts: int
    pending_workouts: int
    current_streak: int
    total_attendance: int
    membership_status: str
    membership_valid_till: Optional[str] = None
    assigned_trainer: Optional[Dict[str, Any]] = None
