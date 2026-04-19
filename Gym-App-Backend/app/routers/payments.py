from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.schemas.payment_schema import PaymentResponse, BillingHistoryResponse
from app.schemas.subscription_schema import CancelSubscriptionRequest
from app.models import User
from app.utils.dependencies import require_role


router = APIRouter(prefix="/api/payments", tags=["Payments"])


# ==================== WEBHOOK ====================

@router.post("/webhook")
async def payment_webhook(payload: dict, db=Depends(get_database)):
    event_type = payload.get("type")

    if event_type == "payment_success":
        data = payload["data"]

        await db.payments.insert_one({
            "member_id": ObjectId(data["member_id"]),
            "amount": data["amount"],
            "currency": "USD",
            "payment_provider": "stripe",
            "payment_status": "success",
            "transaction_id": data["transaction_id"],
            "created_at": datetime.utcnow()
        })

    return {"status": "processed"}


# ==================== BILLING HISTORY ====================

@router.get("/billing-history", response_model=BillingHistoryResponse)
async def billing_history(
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    payments = await db.payments.find({
        "member_id": ObjectId(str(current_user.id))
    }).to_list(100)

    response = [
        PaymentResponse(
            payment_id=str(p["_id"]),
            amount=p["amount"],
            payment_status=p["payment_status"],
            transaction_id=p["transaction_id"],
            created_at=p["created_at"]
        )
        for p in payments
    ]

    return BillingHistoryResponse(
        payments=response,
        total=len(response)
    )


# ==================== CANCEL SUBSCRIPTION ====================

@router.post("/cancel-subscription")
async def cancel_subscription(
    request: CancelSubscriptionRequest,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    result = await db.subscriptions.update_one(
        {"member_id": ObjectId(str(current_user.id)), "status": "active"},
        {
            "$set": {
                "status": "cancelled",
                "cancelled_at": datetime.utcnow(),
                "auto_renew": False
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Active subscription not found")

    return {"message": "Subscription cancelled successfully"}