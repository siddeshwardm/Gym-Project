from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .user import PyObjectId


class Payment(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    member_id: PyObjectId
    amount: float
    currency: str = "USD"

    payment_provider: str  # stripe, paypal
    payment_status: str  # success, failed, pending

    transaction_id: str
    invoice_url: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}