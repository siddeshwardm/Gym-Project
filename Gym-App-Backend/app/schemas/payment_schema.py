from typing import List
from pydantic import BaseModel
from datetime import datetime


class PaymentResponse(BaseModel):
    payment_id: str
    amount: float
    payment_status: str
    transaction_id: str
    created_at: datetime


class BillingHistoryResponse(BaseModel):
    payments: List[PaymentResponse]
    total: int