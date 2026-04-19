from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from typing import List
from datetime import datetime
from app.core.database import get_database
from app.models import User
from app.utils.dependencies import require_roles, require_role
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["Engagement & Social"])

class MessageCreate(BaseModel):
    receiver_id: str
    content: str

@router.post("/messages")
async def send_message(
    request: MessageCreate,
    current_user: User = Depends(require_roles(["member", "trainer"])),
    db=Depends(get_database)
):
    """Send a direct message to a trainer or assigned member"""
    now = datetime.utcnow()
    message = {
        "sender_id": ObjectId(str(current_user.id)),
        "receiver_id": ObjectId(request.receiver_id),
        "content": request.content,
        "timestamp": now,
        "is_read": False
    }
    await db.messages.insert_one(message)
    
    # Trigger a notification for the receiver
    notification = {
        "user_id": ObjectId(request.receiver_id),
        "message": f"New message from {current_user.name}: {request.content[:50]}...",
        "type": "new_message",
        "is_read": False,
        "created_at": now
    }
    await db.notifications.insert_one(notification)
    
    return {"message": "Message sent"}

@router.post("/bulk-message")
async def send_bulk_message(
    content: str,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin sends a message and notification to all active members"""
    members = await db.users.find({"role": "member", "is_active": True}).to_list(length=None)
    if not members:
        return {"message": "No active members found."}

    now = datetime.utcnow()
    admin_id = ObjectId(str(current_user.id))
    
    messages = []
    notifications = []
    
    for member in members:
        member_id = member["_id"]
        messages.append({"sender_id": admin_id, "receiver_id": member_id, "content": content, "timestamp": now, "is_read": False})
        notifications.append({
            "user_id": member_id, 
            "message": f"Admin Message: {content[:50]}...", 
            "type": "admin_message", "is_read": False, "created_at": now
        })

    await db.messages.insert_many(messages)
    await db.notifications.insert_many(notifications)
    return {"message": f"Bulk messages and notifications sent to {len(members)} members."}

@router.get("/messages/{user_id}")
async def get_messages(
    user_id: str,
    current_user: User = Depends(require_roles(["member", "trainer"])),
    db=Depends(get_database)
):
    """Get message history with a specific user"""
    query = {
        "$or": [
            {"sender_id": ObjectId(str(current_user.id)), "receiver_id": ObjectId(user_id)},
            {"sender_id": ObjectId(user_id), "receiver_id": ObjectId(str(current_user.id))}
        ]
    }
    messages = await db.messages.find(query).sort("timestamp", 1).to_list(100)
    for m in messages:
        m["id"] = str(m.pop("_id"))
        m["sender_id"] = str(m["sender_id"])
        m["receiver_id"] = str(m["receiver_id"])
    return messages

@router.get("/challenges/leaderboard")
async def get_leaderboard(db=Depends(get_database)):
    """Get community leaderboard based on workout completion counts"""
    pipeline = [
        {"$match": {"status": "completed"}},
        {"$group": {
            "_id": "$member_id",
            "total_workouts": {"$sum": 1}
        }},
        {"$sort": {"total_workouts": -1}},
        {"$limit": 10},
        {"$lookup": {
            "from": "users",
            "localField": "_id",
            "foreignField": "_id",
            "as": "user_info"
        }},
        {"$unwind": "$user_info"},
        {"$project": {
            "member_id": {"$toString": "$_id"},
            "name": "$user_info.name",
            "total_workouts": 1,
            "_id": 0
        }}
    ]
    return await db.member_workouts.aggregate(pipeline).to_list(10)