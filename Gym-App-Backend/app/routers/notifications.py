from fastapi import APIRouter, Depends, HTTPException, status, Query
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.schemas.notification_schema import NotificationResponse, BroadcastRequest, SendToMembersRequest
from app.models import User
from app.utils.dependencies import require_roles, require_role


router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("/")
async def get_notifications(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get user's notifications with pagination"""
    notifications = await db.notifications.find({
        "member_id": ObjectId(str(current_user.id))
    }).skip(offset).limit(limit).to_list(limit)

    unread_count = await db.notifications.count_documents({
        "member_id": ObjectId(str(current_user.id)),
        "is_read": False
    })

    return {
        "notifications": [
            {
                "_id": str(n["_id"]),
                "member_id": str(n["member_id"]),
                "title": n.get("title", "Notification"),
                "message": n.get("message", ""),
                "type": n.get("type", "info"),
                "is_read": n.get("is_read", False),
                "action_url": n.get("action_url"),
                "created_at": n.get("created_at", datetime.utcnow())
            }
            for n in notifications
        ],
        "unread_count": unread_count,
        "total": await db.notifications.count_documents({"member_id": ObjectId(str(current_user.id))})
    }


@router.patch("/{notification_id}/read")
async def mark_as_read(
    notification_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Mark a notification as read"""
    try:
        result = await db.notifications.update_one(
            {
                "_id": ObjectId(notification_id),
                "member_id": ObjectId(str(current_user.id))
            },
            {"$set": {"is_read": True}}
        )
        if result.matched_count == 0:
            return {"message": "Notification not found"}
        return {"message": "Marked as read"}
    except Exception as e:
        return {"message": f"Error: {str(e)}"}


@router.patch("/mark-all-read")
async def mark_all_as_read(
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Mark all notifications as read"""
    try:
        await db.notifications.update_many(
            {"member_id": ObjectId(str(current_user.id))},
            {"$set": {"is_read": True}}
        )
        return {"message": "All notifications marked as read"}
    except Exception as e:
        return {"message": f"Error: {str(e)}"}


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Delete a notification"""
    try:
        result = await db.notifications.delete_one(
            {
                "_id": ObjectId(notification_id),
                "member_id": ObjectId(str(current_user.id))
            }
        )
        if result.deleted_count == 0:
            return {"message": "Notification not found"}
        return {"message": "Notification deleted"}
    except Exception as e:
        return {"message": f"Error: {str(e)}"}


@router.get("/unread-count")
async def get_unread_count(
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get unread notification count"""
    unread_count = await db.notifications.count_documents({
        "member_id": ObjectId(str(current_user.id)),
        "is_read": False
    })
    return {"unread_count": unread_count}

@router.post("/broadcast", status_code=status.HTTP_201_CREATED)
async def broadcast_notification(
    payload: BroadcastRequest,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin broadcasts a notification to all active users (optionally filtered by role)."""
    user_query: dict = {"is_active": True}
    if payload.target_role:
        user_query["role"] = payload.target_role

    members = await db.users.find(user_query).to_list(length=None)
    
    if not members:
        return {"message": "No active members found to notify."}

    now = datetime.utcnow()
    notifications = [
        {
            "member_id": member["_id"],
            "title": payload.title,
            "message": payload.message,
            "type": payload.type,
            "is_read": False,
            "action_url": None,
            "created_at": now
        } for member in members
    ]
    
    result = await db.notifications.insert_many(notifications)
    return {
        "message": f"Broadcast sent to {len(result.inserted_ids)} members.",
        "sent_to": len(result.inserted_ids)
    }


@router.post("/send-to-members", status_code=status.HTTP_201_CREATED)
async def send_to_members(
    payload: SendToMembersRequest,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database),
):
    """Send a notification to specific members by id."""
    if not payload.member_ids:
        raise HTTPException(status_code=400, detail="member_ids is required")

    now = datetime.utcnow()
    notifications = []
    for member_id in payload.member_ids:
        try:
            oid = ObjectId(member_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid member_id")
        notifications.append(
            {
                "member_id": oid,
                "title": payload.title,
                "message": payload.message,
                "type": payload.type,
                "is_read": False,
                "action_url": payload.action_url,
                "created_at": now,
            }
        )

    result = await db.notifications.insert_many(notifications)
    return {"message": "Notifications sent", "sent_to": len(result.inserted_ids)}
