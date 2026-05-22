from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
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
        
    return {"message": "Trainer approved successfully", "is_approved": True}