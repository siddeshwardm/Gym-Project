from fastapi import APIRouter, Depends, HTTPException, Query, status
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.schemas.message_schema import (
    MessageCreateRequest,
    MessageResponse,
    MessageSendRequest,
    MessageItem,
    MessageListResponse,
    ConversationItem,
    ConversationListResponse,
    BulkSendRequest,
)
from app.models import User
from app.utils.dependencies import require_roles


router = APIRouter(prefix="/api/messages", tags=["Messages"])


def to_object_id(id_str: str, name: str = "id") -> ObjectId:
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=400, detail=f"Invalid {name}")


def _serialize_message(doc: dict) -> MessageItem:
    return MessageItem(
        _id=str(doc["_id"]),
        sender_id=str(doc["sender_id"]),
        recipient_id=str(doc["receiver_id"]),
        content=doc.get("content", ""),
        attachment_url=doc.get("attachment_url"),
        is_read=bool(doc.get("is_read", False)),
        sent_at=doc.get("created_at") or datetime.now(timezone.utc).replace(tzinfo=None),
        read_at=doc.get("read_at"),
    )


@router.post("/", response_model=MessageResponse)
async def send_message(
    request: MessageCreateRequest,
    current_user: User = Depends(require_roles(["member", "trainer"])),
    db=Depends(get_database)
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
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
        "member_id": ObjectId(request.receiver_id),
        "title": "New message",
        "message": f"New message from {current_user.name}: {request.content[:50]}...",
        "type": "new_message",
        "is_read": False,
        "action_url": None,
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


@router.post("/send", response_model=MessageItem, status_code=status.HTTP_201_CREATED)
async def send_message_v2(
    request: MessageSendRequest,
    current_user: User = Depends(require_roles(["member", "trainer"])),
    db=Depends(get_database),
):
    receiver_id = to_object_id(request.recipient_id, "recipient_id")

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    msg = {
        "sender_id": ObjectId(str(current_user.id)),
        "receiver_id": receiver_id,
        "content": request.content,
        "attachment_url": request.attachment_url,
        "is_read": False,
        "created_at": now,
        "read_at": None,
    }

    result = await db.messages.insert_one(msg)

    await db.notifications.insert_one(
        {
            "member_id": receiver_id,
            "title": "New message",
            "message": f"New message from {current_user.name}: {request.content[:50]}...",
            "type": "new_message",
            "is_read": False,
            "action_url": None,
            "created_at": now,
        }
    )

    created = await db.messages.find_one({"_id": result.inserted_id})
    return _serialize_message(created)


@router.get("/conversations", response_model=ConversationListResponse)
async def get_conversations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database),
):
    user_id = ObjectId(str(current_user.id))
    skip = (page - 1) * page_size

    # Build conversations by grouping messages by the "other participant".
    pipeline = [
        {
            "$match": {
                "$or": [{"sender_id": user_id}, {"receiver_id": user_id}],
            }
        },
        {"$sort": {"created_at": -1}},
        {
            "$addFields": {
                "participant_id": {
                    "$cond": [{"$eq": ["$sender_id", user_id]}, "$receiver_id", "$sender_id"]
                }
            }
        },
        {
            "$group": {
                "_id": "$participant_id",
                "last_message": {"$first": "$content"},
                "last_message_time": {"$first": "$created_at"},
                "unread_count": {
                    "$sum": {
                        "$cond": [
                            {
                                "$and": [
                                    {"$eq": ["$receiver_id", user_id]},
                                    {"$ne": ["$is_read", True]},
                                ]
                            },
                            1,
                            0,
                        ]
                    }
                },
            }
        },
        {"$sort": {"last_message_time": -1}},
        {"$skip": skip},
        {"$limit": page_size},
        {
            "$lookup": {
                "from": "users",
                "localField": "_id",
                "foreignField": "_id",
                "as": "participant",
            }
        },
        {"$unwind": {"path": "$participant", "preserveNullAndEmptyArrays": True}},
        {
            "$project": {
                "_id": 1,
                "participant_name": {"$ifNull": ["$participant.name", "Unknown"]},
                "last_message": 1,
                "last_message_time": 1,
                "unread_count": 1,
            }
        },
    ]

    conversations_raw = await db.messages.aggregate(pipeline).to_list(length=page_size)

    # Total unique participants (for UI pagination).
    total_pipeline = [
        {
            "$match": {
                "$or": [{"sender_id": user_id}, {"receiver_id": user_id}],
            }
        },
        {
            "$addFields": {
                "participant_id": {
                    "$cond": [{"$eq": ["$sender_id", user_id]}, "$receiver_id", "$sender_id"]
                }
            }
        },
        {"$group": {"_id": "$participant_id"}},
        {"$count": "total"},
    ]
    total_raw = await db.messages.aggregate(total_pipeline).to_list(length=1)
    total = int(total_raw[0]["total"]) if total_raw else 0

    conversations = [
        ConversationItem(
            participant_id=str(c["_id"]),
            participant_name=c.get("participant_name", "Unknown"),
            last_message=c.get("last_message", ""),
            last_message_time=c.get("last_message_time") or datetime.now(timezone.utc).replace(tzinfo=None),
            unread_count=int(c.get("unread_count", 0)),
        )
        for c in conversations_raw
    ]

    return ConversationListResponse(conversations=conversations, total=total)


@router.get("/search", response_model=MessageListResponse)
async def search_messages(
    q: str = Query(..., min_length=1),
    recipient_id: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database),
):
    me = ObjectId(str(current_user.id))

    base_query: dict = {
        "$or": [{"sender_id": me}, {"receiver_id": me}],
        "content": {"$regex": q, "$options": "i"},
    }

    if recipient_id:
        other = to_object_id(recipient_id, "recipient_id")
        base_query = {
            "$or": [
                {"sender_id": me, "receiver_id": other},
                {"sender_id": other, "receiver_id": me},
            ],
            "content": {"$regex": q, "$options": "i"},
        }

    total = await db.messages.count_documents(base_query)
    skip = (page - 1) * page_size
    docs = (
        await db.messages.find(base_query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(page_size)
        .to_list(length=page_size)
    )

    return MessageListResponse(messages=[_serialize_message(d) for d in docs], total=total, page=page)


@router.post("/bulk-send")
async def bulk_send(
    request: BulkSendRequest,
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database),
):
    sender_id = ObjectId(str(current_user.id))
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    recipient_object_ids: list[ObjectId] = []
    for rid in request.recipient_ids:
        recipient_object_ids.append(to_object_id(rid, "recipient_id"))

    messages = [
        {
            "sender_id": sender_id,
            "receiver_id": rid,
            "content": request.content,
            "attachment_url": request.attachment_url,
            "is_read": False,
            "created_at": now,
            "read_at": None,
        }
        for rid in recipient_object_ids
    ]

    if messages:
        await db.messages.insert_many(messages)

        notifications = [
            {
                "member_id": rid,
                "title": "New message",
                "message": f"New message from {current_user.name}: {request.content[:50]}...",
                "type": "new_message",
                "is_read": False,
                "action_url": None,
                "created_at": now,
            }
            for rid in recipient_object_ids
        ]
        await db.notifications.insert_many(notifications)

    return {"message": "Messages sent", "sent_count": len(messages)}


@router.get("/{user_id}", response_model=MessageListResponse)
async def get_messages_with_user(
    user_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database),
):
    other_id = to_object_id(user_id, "user_id")
    me = ObjectId(str(current_user.id))

    query = {
        "$or": [
            {"sender_id": me, "receiver_id": other_id},
            {"sender_id": other_id, "receiver_id": me},
        ]
    }

    total = await db.messages.count_documents(query)
    skip = (page - 1) * page_size
    docs = (
        await db.messages.find(query)
        .sort("created_at", -1)
        .skip(skip)
        .limit(page_size)
        .to_list(length=page_size)
    )

    return MessageListResponse(messages=[_serialize_message(d) for d in docs], total=total, page=page)


@router.patch("/{message_id}/read")
async def mark_message_as_read(
    message_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database),
):
    msg_id = to_object_id(message_id, "message_id")
    me = ObjectId(str(current_user.id))

    result = await db.messages.update_one(
        {"_id": msg_id, "receiver_id": me},
        {"$set": {"is_read": True, "read_at": datetime.now(timezone.utc).replace(tzinfo=None)}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Message not found")

    return {"message": "Marked as read"}


@router.delete("/{message_id}")
async def delete_message(
    message_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database),
):
    msg_id = to_object_id(message_id, "message_id")
    me = ObjectId(str(current_user.id))

    result = await db.messages.delete_one(
        {"_id": msg_id, "$or": [{"sender_id": me}, {"receiver_id": me}]}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Message deleted"}
