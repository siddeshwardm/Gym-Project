from pydantic import BaseModel
from datetime import datetime


class NotificationResponse(BaseModel):
    _id: str
    member_id: str
    title: str
    message: str
    type: str
    is_read: bool
    action_url: str | None = None
    created_at: datetime