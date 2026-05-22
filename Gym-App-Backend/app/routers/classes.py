from fastapi import APIRouter, Depends, HTTPException, Query, status
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.schemas.class_schema import (
    ClassCreateRequest, ClassUpdateRequest, ClassResponse, ClassListResponse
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
        "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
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
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    trainer_id: str | None = Query(None),
    db=Depends(get_database)
):
    query: dict = {}
    if trainer_id:
        query["trainer_id"] = to_object_id(trainer_id, "trainer_id")

    skip = (page - 1) * page_size
    classes = await db.classes.find(query).sort("scheduled_at", 1).skip(skip).limit(page_size).to_list(page_size)
    total = await db.classes.count_documents(query)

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

    return ClassListResponse(classes=response, total=total)


@router.get("/{class_id}", response_model=ClassResponse)
async def get_class_by_id(class_id: str, db=Depends(get_database)):
    class_oid = to_object_id(class_id, "class_id")
    c = await db.classes.find_one({"_id": class_oid})
    if not c:
        raise HTTPException(status_code=404, detail="Class not found")

    booked_count = len(c.get("booked_members", []))
    return ClassResponse(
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
        status=c.get("status", "scheduled"),
        created_at=c.get("created_at", datetime.now(timezone.utc).replace(tzinfo=None)),
    )


@router.put("/{class_id}", response_model=ClassResponse)
async def update_class(
    class_id: str,
    request: ClassUpdateRequest,
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database),
):
    class_oid = to_object_id(class_id, "class_id")

    update: dict = {k: v for k, v in request.model_dump(exclude_none=True).items()}
    if not update:
        c = await db.classes.find_one({"_id": class_oid})
        if not c:
            raise HTTPException(status_code=404, detail="Class not found")
        booked_count = len(c.get("booked_members", []))
        return ClassResponse(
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
            status=c.get("status", "scheduled"),
            created_at=c.get("created_at", datetime.now(timezone.utc).replace(tzinfo=None)),
        )

    # Trainers can only update their own classes.
    if current_user.role == "trainer":
        owned = await db.classes.find_one({"_id": class_oid, "trainer_id": ObjectId(str(current_user.id))})
        if not owned:
            raise HTTPException(status_code=403, detail="Not allowed to update this class")

    await db.classes.update_one({"_id": class_oid}, {"$set": update})
    c = await db.classes.find_one({"_id": class_oid})
    if not c:
        raise HTTPException(status_code=404, detail="Class not found")

    booked_count = len(c.get("booked_members", []))
    return ClassResponse(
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
        status=c.get("status", "scheduled"),
        created_at=c.get("created_at", datetime.now(timezone.utc).replace(tzinfo=None)),
    )


@router.delete("/{class_id}")
async def delete_class(
    class_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database),
):
    class_oid = to_object_id(class_id, "class_id")

    if current_user.role == "trainer":
        owned = await db.classes.find_one({"_id": class_oid, "trainer_id": ObjectId(str(current_user.id))})
        if not owned:
            raise HTTPException(status_code=403, detail="Not allowed to delete this class")

    result = await db.classes.delete_one({"_id": class_oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Class not found")

    # Best-effort cleanup of related bookings.
    await db.bookings.delete_many({"class_id": class_oid})
    return {"message": "Class deleted"}


@router.get("/{class_id}/attendees")
async def get_class_attendees(class_id: str, db=Depends(get_database)):
    class_oid = to_object_id(class_id, "class_id")
    c = await db.classes.find_one({"_id": class_oid})
    if not c:
        raise HTTPException(status_code=404, detail="Class not found")

    booked_count = len(c.get("booked_members", []))
    return {"attendees": booked_count, "total": int(c.get("capacity", 0))}
