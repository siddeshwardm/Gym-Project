from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    _id: str
    member_id: str
    title: str
    message: str
    type: str
    is_read: bool
    action_url: Optional[str] = None
    created_at: datetime


class BroadcastRequest(BaseModel):
    title: str = "Gym Announcement"
    message: str = "New notification"
    type: str = "info"
    target_role: Optional[str] = None  # e.g. "member", "trainer", "admin"


class SendToMembersRequest(BaseModel):
    member_ids: List[str]
    title: str
    message: str
    type: str = "info"
    action_url: Optional[str] = None
