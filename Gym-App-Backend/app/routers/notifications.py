from fastapi import APIRouter, Depends, status
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.schemas.notification_schema import NotificationResponse
from app.models import User
from app.utils.dependencies import require_roles, require_role


router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("/", response_model=list[NotificationResponse])
async def get_notifications(
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    notifications = await db.notifications.find({
        "user_id": ObjectId(str(current_user.id))
    }).to_list(100)

    return [
        NotificationResponse(
            notification_id=str(n["_id"]),
            message=n["message"],
            type=n["type"],
            is_read=n["is_read"]
        )
        for n in notifications
    ]

@router.post("/broadcast", status_code=status.HTTP_201_CREATED)
async def broadcast_notification(
    message: str,
    notification_type: str = "gym_announcement",
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin broadcasts a notification to all active members (e.g., holiday closures)"""
    members = await db.users.find({"role": "member", "is_active": True}).to_list(length=None)
    
    if not members:
        return {"message": "No active members found to notify."}

    now = datetime.utcnow()
    notifications = [
        {
            "user_id": member["_id"],
            "message": message,
            "type": notification_type,
            "is_read": False,
            "created_at": now
        } for member in members
    ]
    
    await db.notifications.insert_many(notifications)
    return {"message": f"Broadcast sent to {len(notifications)} members."}