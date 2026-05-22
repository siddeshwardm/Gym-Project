from fastapi import APIRouter, Depends, HTTPException, Query, status
from bson import ObjectId
from datetime import datetime, timezone
from typing import List
from uuid import uuid4
from app.core.database import get_database
from app.schemas import (
    MembershipPlanCreate, MembershipPlanUpdate,
    MembershipPricingResponse, MembershipComparisonResponse
)
from app.models import User, MembershipPlan
from app.utils.dependencies import get_current_user, require_role
from app.utils.helpers import convert_objectid_to_str
from app.services.membership_pricing import membership_pricing

router = APIRouter(prefix="/membership", tags=["Membership"])

def to_object_id(id_str: str, name: str = "id"):
    """Safely convert a string to ObjectId or raise a 400 HTTPException."""
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid {name} format")


@router.get("/pricing", response_model=MembershipPricingResponse)
async def get_membership_pricing(
    tier: str,
    duration: str,
    current_user: User = Depends(get_current_user)
):
    """Get pricing for a specific tier and duration"""
    try:
        pricing = membership_pricing.calculate_price(tier, duration)
        return MembershipPricingResponse(**pricing)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/pricing/all")
async def get_all_membership_pricing(
    current_user: User = Depends(get_current_user)
):
    """Get all available pricing options"""
    return membership_pricing.get_all_pricing_options()


@router.get("/pricing/compare/{tier}", response_model=MembershipComparisonResponse)
async def compare_membership_pricing(
    tier: str,
    current_user: User = Depends(get_current_user)
):
    """Compare monthly vs yearly pricing for a tier"""
    try:
        comparison = membership_pricing.compare_savings(tier)
        return MembershipComparisonResponse(**comparison)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/purchase")
async def purchase_membership(
    plan_data: MembershipPlanCreate,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Purchase a membership plan"""
    valid_tiers = ["standard", "pro", "elite"]
    valid_durations = ["monthly", "quarterly", "half_yearly", "yearly"]

    if plan_data.tier not in valid_tiers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid tier. Must be one of: {', '.join(valid_tiers)}"
        )

    if plan_data.duration not in valid_durations:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid duration. Must be one of: {', '.join(valid_durations)}"
        )

    # Check if user already has this specific plan active
    current_plan = current_user.membership_plan
    # current_plan is a Pydantic model, so we use dot notation or getattr instead of .get()
    if current_plan and getattr(current_plan, "is_active", False):
        if getattr(current_plan, "tier", None) == plan_data.tier and \
           getattr(current_plan, "duration", None) == plan_data.duration:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"You already have an active {plan_data.tier.capitalize()} ({plan_data.duration.replace('_', ' ')}) membership."
            )

    # Calculate pricing
    try:
        pricing = membership_pricing.calculate_price(plan_data.tier, plan_data.duration)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    # Create membership plan
    membership_plan = {
        "tier": plan_data.tier,
        "duration": plan_data.duration,
        "amount": pricing["final_amount"],
        "valid_till": pricing["valid_until"],
        "is_active": True,
        "features": pricing["features"],
        "purchased_at": datetime.now(timezone.utc).replace(tzinfo=None)
    }

    # Update user's membership
    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": {"membership_plan": membership_plan}}
    )

    # Record a payment + subscription (simple internal bookkeeping).
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    subscription = {
        "member_id": ObjectId(str(current_user.id)),
        "plan_id": plan_data.tier,
        "plan_name": f"{plan_data.tier}-{plan_data.duration}",
        "status": "active",
        "start_date": now,
        "renewal_date": now,
        "auto_renew": True,
        "created_at": now,
    }
    sub_result = await db.subscriptions.insert_one(subscription)

    payment = {
        "member_id": ObjectId(str(current_user.id)),
        "amount": float(pricing["final_amount"]),
        "currency": "USD",
        "payment_method": "membership",
        "status": "completed",
        "payment_status": "success",
        "subscription_id": sub_result.inserted_id,
        "transaction_id": uuid4().hex,
        "description": f"Membership purchase: {subscription['plan_name']}",
        "paid_at": now,
        "created_at": now,
    }
    await db.payments.insert_one(payment)

    # Notify the member
    await db.notifications.insert_one({
        "member_id": ObjectId(str(current_user.id)),
        "title": "Membership Activated",
        "message": f"Your {plan_data.tier.capitalize()} plan ({plan_data.duration.replace('_', ' ')}) is now active. Welcome!",
        "type": "membership_updated",
        "is_read": False,
        "created_at": now
    })

    # Notify admins about the purchase
    admins = await db.users.find({"role": "admin", "is_active": True}).to_list(length=None)
    for admin in admins:
        await db.notifications.insert_one({
            "member_id": admin["_id"],
            "title": "New Plan Purchase",
            "message": f"Member {current_user.name} ({current_user.email}) has purchased the {plan_data.tier.capitalize()} {plan_data.duration} plan.",
            "type": "payment_received",
            "is_read": False,
            "created_at": now
        })

    return {
        "message": "Membership purchased successfully",
        "membership_plan": membership_plan,
        "pricing_breakdown": pricing["breakdown"]
    }


@router.put("/{member_id}")
async def update_member_membership(
    member_id: str,
    membership_update: MembershipPlanUpdate,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin endpoint to update a member's membership"""
    member_oid = to_object_id(member_id, "member_id")
    member = await db.users.find_one({"_id": member_oid})
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    if member["role"] != "member":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only update membership for members"
        )

    valid_tiers = ["standard", "pro", "elite"]
    valid_durations = ["monthly", "quarterly", "half_yearly", "yearly"]

    if membership_update.tier not in valid_tiers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid tier. Must be one of: {', '.join(valid_tiers)}"
        )

    if membership_update.duration not in valid_durations:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid duration. Must be one of: {', '.join(valid_durations)}"
        )

    # Calculate pricing
    try:
        pricing = membership_pricing.calculate_price(membership_update.tier, membership_update.duration)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    membership_plan = {
        "tier": membership_update.tier,
        "duration": membership_update.duration,
        "amount": pricing["final_amount"],
        "valid_till": pricing["valid_until"],
        "is_active": True,
        "features": pricing["features"],
        "updated_at": datetime.now(timezone.utc).replace(tzinfo=None),
        "updated_by": str(current_user.id)
    }

    # Update user's membership
    await db.users.update_one(
        {"_id": member_oid},
        {"$set": {"membership_plan": membership_plan}}
    )

    # Record a payment + subscription for simulation consistency
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    
    # Deactivate existing active subscriptions for this member
    await db.subscriptions.update_many(
        {"member_id": member_oid, "status": "active"},
        {"$set": {"status": "cancelled", "cancelled_at": now}}
    )

    subscription = {
        "member_id": member_oid,
        "plan_id": membership_update.tier,
        "plan_name": f"{membership_update.tier}-{membership_update.duration}",
        "status": "active",
        "start_date": now,
        "renewal_date": now,
        "auto_renew": True,
        "created_at": now,
    }
    sub_result = await db.subscriptions.insert_one(subscription)

    payment = {
        "member_id": member_oid,
        "amount": float(pricing["final_amount"]),
        "currency": "USD",
        "payment_method": "admin_update",
        "status": "completed",
        "payment_status": "success",
        "subscription_id": sub_result.inserted_id,
        "transaction_id": f"ADM-{uuid4().hex[:8].upper()}",
        "description": f"Admin updated membership: {subscription['plan_name']}",
        "paid_at": now,
        "created_at": now,
    }
    await db.payments.insert_one(payment)

    updated_member = await db.users.find_one({"_id": member_oid})
    membership_plan_response = updated_member.get("membership_plan") or {}
    if isinstance(membership_plan_response.get("updated_by"), ObjectId):
        membership_plan_response["updated_by"] = str(membership_plan_response["updated_by"])

    # Create notification for the member about membership update
    notification = {
        "member_id": ObjectId(member_id),
        "title": "Membership updated",
        "message": f"Your membership has been updated to {membership_update.tier} {membership_update.duration}",
        "type": "membership_updated",
        "is_read": False,
        "action_url": None,
        "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
    }
    await db.notifications.insert_one(notification)

    return {
        "message": "Membership updated successfully",
        "member": {
            "id": str(updated_member["_id"]),
            "name": updated_member["name"],
            "email": updated_member["email"],
            "membership_plan": membership_plan_response
        },
        "pricing_breakdown": pricing["breakdown"]
    }


@router.get("/member/{member_id}")
async def get_member_membership(
    member_id: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    if current_user.role == "member" and str(current_user.id) != member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only view your own membership"
        )

    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": ObjectId(member_id)})
        if not member or str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only view membership of assigned members"
            )

    member = await db.users.find_one({"_id": ObjectId(member_id)})
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    if member["role"] != "member":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a member"
        )

    membership_plan = member.get("membership_plan")
    if not membership_plan:
        return {
            "member_id": member_id,
            "membership_plan": None,
            "status": "No active membership"
        }

    is_active = membership_plan.get("is_active", False)
    valid_till = membership_plan.get("valid_till")

    status_text = "Active"
    if valid_till and datetime.now(timezone.utc).replace(tzinfo=None) > valid_till:
        status_text = "Expired"
        is_active = False

    return {
        "member_id": member_id,
        "membership_plan": membership_plan,
        "status": status_text,
        "is_active": is_active
    }


@router.post("/notify-expiring-memberships")
async def notify_expiring_memberships(
    days_ahead: int = 7,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin endpoint to notify members whose memberships expire soon"""
    from datetime import timedelta

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    expiry_date = now + timedelta(days=days_ahead)
    expiring_members = await db.users.find({
        "role": "member",
        "membership_plan.valid_till": {"$lte": expiry_date, "$gt": now},
        "membership_plan.is_active": True
    }).to_list(length=None)

    notifications_created = 0
    messages_sent = 0

    for member in expiring_members:
        days_left = (member["membership_plan"]["valid_till"] - datetime.now(timezone.utc).replace(tzinfo=None)).days

        # Create notification
        notification = {
            "member_id": member["_id"],
            "title": "Membership expiring",
            "message": f"Your {member['membership_plan']['tier']} membership expires in {days_left} days. Renew now to avoid interruption.",
            "type": "membership_expiring",
            "is_read": False,
            "action_url": None,
            "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
        }
        await db.notifications.insert_one(notification)
        notifications_created += 1

        # Send automated message if trainer assigned
        if member.get("assigned_trainer"):
            message = {
                "sender_id": ObjectId(str(current_user.id)),  # Admin sending
                "receiver_id": member["_id"],
                "content": f"Reminder: Your membership expires in {days_left} days. Please renew to continue your fitness journey.",
                "is_read": False,
                "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
            }
            await db.messages.insert_one(message)
            messages_sent += 1

    # Notify the admin who triggered the check about the summary
    await db.notifications.insert_one({
        "member_id": ObjectId(str(current_user.id)),
        "title": "Membership Expiry Run Completed",
        "message": f"Successfully notified {notifications_created} members about upcoming expirations.",
        "type": "overdue_payment",
        "is_read": False,
        "created_at": now
    })

    return {
        "message": f"Notified {notifications_created} members about expiring memberships, sent {messages_sent} automated messages"
    }


@router.get("/billing-history")
async def get_billing_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database),
):
    """Frontend-friendly billing history endpoint."""
    skip = (page - 1) * page_size
    query = {"member_id": ObjectId(str(current_user.id))}

    total = await db.payments.count_documents(query)
    payments = (
        await db.payments.find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(page_size)
        .to_list(page_size)
    )

    return {
        "payments": [
            {
                "_id": str(p["_id"]),
                "member_id": str(p.get("member_id")),
                "amount": float(p.get("amount", 0)),
                "currency": p.get("currency", "USD"),
                "payment_method": p.get("payment_method") or p.get("payment_provider", "unknown"),
                "status": p.get("status") or p.get("payment_status", "pending"),
                "subscription_id": str(p["subscription_id"]) if p.get("subscription_id") else None,
                "transaction_id": p.get("transaction_id", ""),
                "description": p.get("description", ""),
                "paid_at": p.get("paid_at"),
                "created_at": p.get("created_at"),
            }
            for p in payments
        ],
        "total": total,
        "page": page,
    }


@router.get("/subscriptions")
async def get_subscriptions(
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database),
):
    """Frontend-friendly subscriptions endpoint."""
    subs = await db.subscriptions.find({"member_id": ObjectId(str(current_user.id))}).sort("created_at", -1).to_list(200)
    return {
        "subscriptions": [
            {
                "_id": str(s["_id"]),
                "member_id": str(s.get("member_id")),
                "plan_id": s.get("plan_id", ""),
                "plan_name": s.get("plan_name", ""),
                "status": s.get("status", ""),
                "start_date": s.get("start_date"),
                "renewal_date": s.get("renewal_date"),
                "auto_renew": bool(s.get("auto_renew", False)),
                "created_at": s.get("created_at"),
            }
            for s in subs
        ],
        "total": len(subs),
    }
