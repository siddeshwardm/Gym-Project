from pydantic import BaseModel
from datetime import datetime


class MessageCreateRequest(BaseModel):
    receiver_id: str
    content: str


class MessageResponse(BaseModel):
    message_id: str
    sender_id: str
    receiver_id: str
    content: str
    created_at: datetime