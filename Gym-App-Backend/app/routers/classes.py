from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from typing import List
from datetime import datetime
from app.core.database import get_database
from app.schemas.class_schema import (
    ClassCreateRequest, ClassResponse, ClassListResponse
)
from app.models import User
from app.utils.dependencies import require_roles


router = APIRouter(prefix="/api/classes", tags=["Classes"])


def to_object_id(id_str: str, name: str = "id"):
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=400, detail=f"Invalid {name}")


# ==================== CREATE CLASS ====================

@router.post("/", response_model=ClassResponse)
async def create_class(
    request: ClassCreateRequest,
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database)
):
    class_data = {
        "name": request.name,
        "description": request.description,
        "trainer_id": ObjectId(str(current_user.id)),
        "trainer_name": current_user.name,
        "capacity": request.capacity,
        "booked_members": [],
        "scheduled_at": request.scheduled_at,
        "duration": request.duration,
        "status": "scheduled",
        "created_at": datetime.utcnow()
    }

    result = await db.classes.insert_one(class_data)
    created = await db.classes.find_one({"_id": result.inserted_id})

    return ClassResponse(
        class_id=str(created["_id"]),
        name=created["name"],
        description=created.get("description"),
        trainer_id=str(created["trainer_id"]),
        trainer_name=created.get("trainer_name"),
        capacity=created["capacity"],
        booked_count=0,
        available_slots=created["capacity"],
        scheduled_at=created["scheduled_at"],
        duration=created["duration"],
        status=created["status"],
        created_at=created["created_at"]
    )


# ==================== LIST CLASSES ====================

@router.get("/", response_model=ClassListResponse)
async def list_classes(
    db=Depends(get_database)
):
    classes = await db.classes.find().to_list(100)

    response = []
    for c in classes:
        booked_count = len(c.get("booked_members", []))
        response.append(ClassResponse(
            class_id=str(c["_id"]),
            name=c["name"],
            description=c.get("description"),
            trainer_id=str(c["trainer_id"]),
            trainer_name=c.get("trainer_name"),
            capacity=c["capacity"],
            booked_count=booked_count,
            available_slots=c["capacity"] - booked_count,
            scheduled_at=c["scheduled_at"],
            duration=c["duration"],
            status=c["status"],
            created_at=c["created_at"]
        ))

    return ClassListResponse(classes=response, total=len(response))