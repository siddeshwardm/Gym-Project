from typing import Optional
from pydantic import BaseModel


class CancelSubscriptionRequest(BaseModel):
    reason: Optional[str] = None


class SubscriptionResponse(BaseModel):
    subscription_id: str
    status: str
    tier: str