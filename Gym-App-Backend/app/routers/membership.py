from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from datetime import datetime
from typing import List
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
    valid_tiers = ["standard", "premium", "elite"]
    valid_durations = ["monthly", "yearly"]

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
        "purchased_at": datetime.utcnow()
    }

    # Update user's membership
    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": {"membership_plan": membership_plan}}
    )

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

    valid_tiers = ["standard", "premium", "elite"]
    valid_durations = ["monthly", "yearly"]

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
        "updated_at": datetime.utcnow(),
        "updated_by": str(current_user.id)
    }

    await db.users.update_one(
        {"_id": member_oid},
        {"$set": {"membership_plan": membership_plan}}
    )

    updated_member = await db.users.find_one({"_id": member_oid})
    membership_plan_response = updated_member.get("membership_plan") or {}
    if isinstance(membership_plan_response.get("updated_by"), ObjectId):
        membership_plan_response["updated_by"] = str(membership_plan_response["updated_by"])

    # Create notification for the member about membership update
    notification = {
        "user_id": ObjectId(member_id),
        "message": f"Your membership has been updated to {membership_update.tier} {membership_update.duration}",
        "type": "membership_updated",
        "is_read": False,
        "created_at": datetime.utcnow()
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
    if valid_till and datetime.utcnow() > valid_till:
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

    expiry_date = datetime.utcnow() + timedelta(days=days_ahead)
    expiring_members = await db.users.find({
        "role": "member",
        "membership_plan.valid_till": {"$lte": expiry_date, "$gt": datetime.utcnow()},
        "membership_plan.is_active": True
    }).to_list(length=None)

    notifications_created = 0
    messages_sent = 0

    for member in expiring_members:
        days_left = (member["membership_plan"]["valid_till"] - datetime.utcnow()).days

        # Create notification
        notification = {
            "user_id": member["_id"],
            "message": f"Your {member['membership_plan']['tier']} membership expires in {days_left} days. Renew now to avoid interruption.",
            "type": "membership_expiring",
            "is_read": False,
            "created_at": datetime.utcnow()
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
                "created_at": datetime.utcnow()
            }
            await db.messages.insert_one(message)
            messages_sent += 1

    return {
        "message": f"Notified {notifications_created} members about expiring memberships, sent {messages_sent} automated messages"
    }