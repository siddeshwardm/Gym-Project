from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field, AliasChoices


class MessageCreateRequest(BaseModel):
    receiver_id: str = Field(validation_alias=AliasChoices("receiver_id", "recipient_id"))
    content: str


class MessageResponse(BaseModel):
    message_id: str
    sender_id: str
    receiver_id: str
    content: str
    created_at: datetime


class MessageSendRequest(BaseModel):
    recipient_id: str = Field(validation_alias=AliasChoices("recipient_id", "receiver_id"))
    content: str
    attachment_url: Optional[str] = None


class MessageItem(BaseModel):
    _id: str
    sender_id: str
    recipient_id: str
    content: str
    attachment_url: Optional[str] = None
    is_read: bool
    sent_at: datetime
    read_at: Optional[datetime] = None


class MessageListResponse(BaseModel):
    messages: List[MessageItem]
    total: int
    page: int


class ConversationItem(BaseModel):
    participant_id: str
    participant_name: str
    last_message: str
    last_message_time: datetime
    unread_count: int


class ConversationListResponse(BaseModel):
    conversations: List[ConversationItem]
    total: int


class BulkSendRequest(BaseModel):
    recipient_ids: List[str]
    content: str
    attachment_url: Optional[str] = None
