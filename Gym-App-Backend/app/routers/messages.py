from fastapi import APIRouter, Depends
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.schemas.message_schema import MessageCreateRequest, MessageResponse
from app.models import User
from app.utils.dependencies import require_roles


router = APIRouter(prefix="/api/messages", tags=["Messages"])


@router.post("/", response_model=MessageResponse)
async def send_message(
    request: MessageCreateRequest,
    current_user: User = Depends(require_roles(["member", "trainer"])),
    db=Depends(get_database)
):
    now = datetime.utcnow()
    msg = {
        "sender_id": ObjectId(str(current_user.id)),
        "receiver_id": ObjectId(request.receiver_id),
        "content": request.content,
        "is_read": False,
        "created_at": now
    }

    result = await db.messages.insert_one(msg)

    # Trigger a notification for the receiver
    notification = {
        "user_id": ObjectId(request.receiver_id),
        "message": f"New message from {current_user.name}: {request.content[:50]}...",
        "type": "new_message",
        "is_read": False,
        "created_at": now
    }
    await db.notifications.insert_one(notification)

    return MessageResponse(
        message_id=str(result.inserted_id),
        sender_id=str(current_user.id),
        receiver_id=request.receiver_id,
        content=request.content,
        created_at=msg["created_at"]
    )