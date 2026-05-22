from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime, timezone
from app.core.database import get_database
from app.schemas.availability_schema import (
    AvailabilityCreateRequest, AvailabilityResponse
)
from app.models import User
from app.utils.dependencies import require_role


router = APIRouter(prefix="/api/availability", tags=["Availability"])


# ==================== SET AVAILABILITY ====================

@router.post("/", response_model=AvailabilityResponse)
async def set_availability(
    request: AvailabilityCreateRequest,
    current_user: User = Depends(require_role("trainer")),
    db=Depends(get_database)
):
    data = {
        "trainer_id": ObjectId(str(current_user.id)),
        "day_of_week": request.day_of_week,
        "start_time": request.start_time,
        "end_time": request.end_time,
        "is_available": True
    }

    result = await db.availability.insert_one(data)

    # Notify admins about trainer schedule update
    admins = await db.users.find({"role": "admin", "is_active": True}).to_list(length=None)
    for admin in admins:
        await db.notifications.insert_one({
            "member_id": admin["_id"],
            "title": "Trainer Schedule Update",
            "message": f"Trainer {current_user.name} updated availability for {request.day_of_week}.",
            "type": "trainer_schedule",
            "is_read": False,
            "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
        })

    return AvailabilityResponse(
        availability_id=str(result.inserted_id),
        trainer_id=str(current_user.id),
        day_of_week=request.day_of_week,
        start_time=request.start_time,
        end_time=request.end_time,
        is_available=True
    )


# ==================== GET TRAINER AVAILABILITY ====================

@router.get("/{trainer_id}", response_model=list[AvailabilityResponse])
async def get_availability(
    trainer_id: str,
    db=Depends(get_database)
):
    records = await db.availability.find({
        "trainer_id": ObjectId(trainer_id)
    }).to_list(100)

    return [
        AvailabilityResponse(
            availability_id=str(r["_id"]),
            trainer_id=str(r["trainer_id"]),
            day_of_week=r["day_of_week"],
            start_time=r["start_time"],
            end_time=r["end_time"],
            is_available=r["is_available"]
        )
        for r in records
    ]