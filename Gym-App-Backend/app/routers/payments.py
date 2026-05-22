from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime
from uuid import uuid4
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
            "payment_method": "stripe",
            "status": "completed",
            "payment_status": "success",  # legacy
            "transaction_id": data["transaction_id"],
            "description": data.get("description", "Payment"),
            "paid_at": datetime.now(timezone.utc).replace(tzinfo=None),
        "created_at": datetime.now(timezone.utc).replace(tzinfo=None),
        })

    return {"status": "processed"}


@router.get("/{payment_id}")
async def get_payment_details(
    payment_id: str,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database),
):
    if not ObjectId.is_valid(payment_id):
        raise HTTPException(status_code=400, detail="Invalid payment_id")

    payment = await db.payments.find_one({"_id": ObjectId(payment_id), "member_id": ObjectId(str(current_user.id))})
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    return {
        "_id": str(payment["_id"]),
        "member_id": str(payment.get("member_id")),
        "amount": float(payment.get("amount", 0)),
        "currency": payment.get("currency", "USD"),
        "payment_method": payment.get("payment_method") or payment.get("payment_provider", "unknown"),
        "status": payment.get("status") or ("completed" if payment.get("payment_status") == "success" else payment.get("payment_status", "pending")),
        "subscription_id": str(payment["subscription_id"]) if payment.get("subscription_id") else None,
        "transaction_id": payment.get("transaction_id", ""),
        "description": payment.get("description", ""),
        "paid_at": payment.get("paid_at"),
        "created_at": payment.get("created_at", datetime.now(timezone.utc).replace(tzinfo=None)),
    }


@router.post("/process")
async def process_payment(
    payload: dict,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database),
):
    """
    Development-friendly payment processor.

    Expected payload keys (frontend):
      - amount: number
      - payment_method: string
      - plan_id?: string
      - description: string
    """
    amount = payload.get("amount")
    payment_method = payload.get("payment_method")
    plan_id = payload.get("plan_id")
    description = payload.get("description", "Payment")

    if amount is None or payment_method is None:
        raise HTTPException(status_code=400, detail="amount and payment_method are required")

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    transaction_id = payload.get("transaction_id") or uuid4().hex

    subscription_oid = None
    if plan_id:
        sub = {
            "member_id": ObjectId(str(current_user.id)),
            "plan_id": str(plan_id),
            "plan_name": str(plan_id),
            "status": "active",
            "start_date": now,
            "renewal_date": now,
            "auto_renew": True,
            "created_at": now,
        }
        sub_result = await db.subscriptions.insert_one(sub)
        subscription_oid = sub_result.inserted_id

    payment = {
        "member_id": ObjectId(str(current_user.id)),
        "amount": float(amount),
        "currency": payload.get("currency", "USD"),
        "payment_method": str(payment_method),
        "status": "completed",
        "payment_status": "success",
        "subscription_id": subscription_oid,
        "transaction_id": transaction_id,
        "description": str(description),
        "paid_at": now,
        "created_at": now,
    }
    result = await db.payments.insert_one(payment)

    return {"payment_id": str(result.inserted_id), "status": payment["status"]}


@router.put("/subscription/{subscription_id}")
async def update_subscription(
    subscription_id: str,
    payload: dict,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database),
):
    if not ObjectId.is_valid(subscription_id):
        raise HTTPException(status_code=400, detail="Invalid subscription_id")

    allowed = {"status", "auto_renew", "renewal_date"}
    update = {k: v for k, v in payload.items() if k in allowed}
    if not update:
        raise HTTPException(status_code=400, detail="No updatable fields provided")

    result = await db.subscriptions.update_one(
        {"_id": ObjectId(subscription_id), "member_id": ObjectId(str(current_user.id))},
        {"$set": update},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Subscription not found")

    sub = await db.subscriptions.find_one({"_id": ObjectId(subscription_id)})
    return {
        "_id": str(sub["_id"]),
        "member_id": str(sub.get("member_id")),
        "plan_id": sub.get("plan_id", ""),
        "plan_name": sub.get("plan_name", ""),
        "status": sub.get("status", ""),
        "start_date": sub.get("start_date"),
        "renewal_date": sub.get("renewal_date"),
        "auto_renew": bool(sub.get("auto_renew", False)),
        "created_at": sub.get("created_at", datetime.utcnow()),
    }


@router.post("/subscription/{subscription_id}/cancel")
async def cancel_subscription_by_id(
    subscription_id: str,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database),
):
    if not ObjectId.is_valid(subscription_id):
        raise HTTPException(status_code=400, detail="Invalid subscription_id")

    result = await db.subscriptions.update_one(
        {"_id": ObjectId(subscription_id), "member_id": ObjectId(str(current_user.id))},
        {"$set": {"status": "cancelled", "cancelled_at": datetime.now(timezone.utc).replace(tzinfo=None), "auto_renew": False}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Subscription not found")

    return {"message": "Subscription cancelled"}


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
                "cancelled_at": datetime.now(timezone.utc).replace(tzinfo=None),
                "auto_renew": False
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Active subscription not found")

    return {"message": "Subscription cancelled successfully"}
