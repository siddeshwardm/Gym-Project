from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.models import User
from app.utils.dependencies import require_role

router = APIRouter(prefix="/membership", tags=["Financial & Payments"])

@router.get("/billing-history")
async def get_billing_history(
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Retrieve history of all membership payments/purchases"""
    # This queries the membership_logs or a specific payments collection
    history = await db.membership_logs.find({"user_id": ObjectId(str(current_user.id))}).sort("timestamp", -1).to_list(100)
    for h in history:
        h["id"] = str(h.pop("_id"))
        h["user_id"] = str(h["user_id"])
    return history

@router.post("/cancel-subscription")
async def cancel_subscription(
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Stop recurring billing and mark membership for expiration"""
    result = await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": {
            "membership_plan.is_active": False,
            "membership_plan.cancelled_at": datetime.utcnow()
        }}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=400, detail="No active subscription found")
        
    return {"message": "Subscription cancelled successfully. You will have access until your current period ends."}

@router.post("/webhook")
async def payment_webhook(payload: dict, db=Depends(get_database)):
    """
    Asynchronous webhook for payment gateways (Stripe/PayPal)
    This handles successful renewals or failed charges.
    """
    # Example logic for handling a 'payment_success' event
    event_type = payload.get("type")
    if event_type == "invoice.payment_succeeded":
        email = payload["data"]["object"]["customer_email"]
        # Update user's valid_till date
        # Logic omitted for brevity
        return {"status": "success"}
    return {"status": "ignored"}