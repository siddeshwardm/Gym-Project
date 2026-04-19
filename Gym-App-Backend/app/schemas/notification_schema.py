from pydantic import BaseModel


class NotificationResponse(BaseModel):
    notification_id: str
    message: str
    type: str
    is_read: bool