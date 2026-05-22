from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from datetime import datetime, timezone
from app.core.database import get_database
from app.models import User
from app.utils.dependencies import require_roles

router = APIRouter(prefix="/admin", tags=["Admin Management"])

@router.put("/users/{user_id}/approve")
async def approve_trainer(
    user_id: str,
    current_user: User = Depends(require_roles(["admin"])),
    db=Depends(get_database)
):
    """Admin approves a pending trainer account"""
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID format")

    result = await db.users.update_one(
        {"_id": user_oid, "role": "trainer"},
        {"$set": {"is_approved": True}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Trainer not found")

    # Notify the trainer that their account has been approved
    await db.notifications.insert_one({
        "member_id": user_oid,
        "title": "Account Approved",
        "message": "Your trainer account has been successfully approved. You can now log in and begin managing members.",
        "type": "info",
        "is_read": False,
        "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
    })
        
    return {"message": "Trainer approved successfully", "is_approved": True}