from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from typing import List
from datetime import datetime
from app.core.database import get_database
from app.schemas.progress_new import (
    ExerciseProgressCreate, ExerciseProgressUpdate,
    ExerciseProgressResponse, ProgressListResponse
)
from app.models import User
from app.utils.dependencies import require_roles

router = APIRouter(prefix="/progress", tags=["Progress"])

def to_object_id(id_str: str, name: str = "id"):
    """Safely convert a string to ObjectId or raise a 400 HTTPException."""
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid {name} format")


@router.post("/log", response_model=ExerciseProgressResponse)
async def log_exercise_progress(
    progress_data: ExerciseProgressCreate,
    current_user: User = Depends(require_roles(["member"])),
    db=Depends(get_database)
):
    """Member logs progress for an exercise in a routine"""
    routine_id = to_object_id(progress_data.routine_id, "routine_id")
    exercise_id = to_object_id(progress_data.exercise_id, "exercise_id")

    # Verify routine exists
    routine = await db.member_workouts.find_one({"_id": routine_id})
    if not routine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Routine not found"
        )

    # Verify member owns this routine
    if str(routine["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only log progress for your own routines"
        )

    # Verify exercise exists in routine
    exercise_found = False
    exercise_name = ""
    for exercise in routine["exercises"]:
        if str(exercise["exercise_id"]) == str(exercise_id):
            exercise_found = True
            exercise_name = exercise["exercise_name"]
            break

    if not exercise_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found in routine"
        )

    # Validate status
    if progress_data.status not in ["completed", "skipped", "in_progress"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status. Must be 'completed', 'skipped', or 'in_progress'"
        )

    progress_dict = {
        "member_id": ObjectId(str(current_user.id)),
        "routine_id": routine_id,
        "exercise_id": exercise_id,
        "exercise_name": exercise_name,
        "sets": progress_data.sets,
        "reps": progress_data.reps,
        "weight": progress_data.weight,
        "status": progress_data.status,
        "notes": progress_data.notes,
        "timestamp": datetime.utcnow()
    }

    result = await db.exercise_progress.insert_one(progress_dict)
    created_progress = await db.exercise_progress.find_one({"_id": result.inserted_id})

    return ExerciseProgressResponse(
        id=str(created_progress["_id"]),
        member_id=str(created_progress["member_id"]),
        routine_id=str(created_progress["routine_id"]),
        exercise_id=str(created_progress["exercise_id"]),
        exercise_name=created_progress["exercise_name"],
        sets=created_progress["sets"],
        reps=created_progress["reps"],
        weight=created_progress.get("weight"),
        status=created_progress["status"],
        notes=created_progress.get("notes"),
        timestamp=created_progress["timestamp"]
    )


@router.get("/member/{member_id}", response_model=ProgressListResponse)
async def get_member_progress(
    member_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get all progress logs for a member"""
    target_member_oid = to_object_id(member_id, "member_id")

    # Member can only view their own progress
    if current_user.role == "member" and str(current_user.id) != member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only view your own progress"
        )

    # Trainer can only view progress of assigned members
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_oid})
        if not member or str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only view progress of assigned members"
            )

    progress_logs = await db.exercise_progress.find(
        {"member_id": target_member_oid}
    ).sort("timestamp", -1).to_list(length=None)

    progress_list = [
        ExerciseProgressResponse(
            id=str(log["_id"]),
            member_id=str(log["member_id"]),
            routine_id=str(log["routine_id"]),
            exercise_id=str(log["exercise_id"]),
            exercise_name=log["exercise_name"],
            sets=log["sets"],
            reps=log["reps"],
            weight=log.get("weight"),
            status=log["status"],
            notes=log.get("notes"),
            timestamp=log["timestamp"]
        )
        for log in progress_logs
    ]

    return ProgressListResponse(
        progress_logs=progress_list,
        total=len(progress_list)
    )


@router.get("/routine/{routine_id}", response_model=ProgressListResponse)
async def get_routine_progress(
    routine_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get all progress logs for a specific routine"""
    target_routine_oid = to_object_id(routine_id, "routine_id")
    # Verify routine exists
    routine = await db.member_workouts.find_one({"_id": target_routine_oid})
    if not routine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Routine not found"
        )

    # Member can only view progress for their own routines
    if current_user.role == "member" and str(routine["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only view progress for your own routines"
        )

    # Trainer can only view progress for routines of assigned members
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": routine["member_id"]})
        if not member or str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only view progress for routines of assigned members"
            )

    progress_logs = await db.exercise_progress.find(
        {"routine_id": target_routine_oid}
    ).sort("timestamp", -1).to_list(length=None)

    progress_list = [
        ExerciseProgressResponse(
            id=str(log["_id"]),
            member_id=str(log["member_id"]),
            routine_id=str(log["routine_id"]),
            exercise_id=str(log["exercise_id"]),
            exercise_name=log["exercise_name"],
            sets=log["sets"],
            reps=log["reps"],
            weight=log.get("weight"),
            status=log["status"],
            notes=log.get("notes"),
            timestamp=log["timestamp"]
        )
        for log in progress_logs
    ]

    return ProgressListResponse(
        progress_logs=progress_list,
        total=len(progress_list)
    )


@router.get("/exercise/{exercise_id}", response_model=ProgressListResponse)
async def get_exercise_progress(
    exercise_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get all progress logs for a specific exercise across all routines"""
    target_exercise_oid = to_object_id(exercise_id, "exercise_id")
    # If member, only show their progress
    query = {"exercise_id": target_exercise_oid}
    if current_user.role == "member":
        query["member_id"] = ObjectId(str(current_user.id))

    # If trainer, only show progress of assigned members
    if current_user.role == "trainer":
        # Get all assigned members
        assigned_members = await db.users.find(
            {"assigned_trainer": ObjectId(str(current_user.id))}
        ).to_list(length=None)

        member_ids = [member["_id"] for member in assigned_members]
        query["member_id"] = {"$in": member_ids}

    progress_logs = await db.exercise_progress.find(query).sort("timestamp", -1).to_list(length=None)

    progress_list = [
        ExerciseProgressResponse(
            id=str(log["_id"]),
            member_id=str(log["member_id"]),
            routine_id=str(log["routine_id"]),
            exercise_id=str(log["exercise_id"]),
            exercise_name=log["exercise_name"],
            sets=log["sets"],
            reps=log["reps"],
            weight=log.get("weight"),
            status=log["status"],
            notes=log.get("notes"),
            timestamp=log["timestamp"]
        )
        for log in progress_logs
    ]

    return ProgressListResponse(
        progress_logs=progress_list,
        total=len(progress_list)
    )


@router.put("/{progress_id}", response_model=ExerciseProgressResponse)
async def update_exercise_progress(
    progress_id: str,
    progress_update: ExerciseProgressUpdate,
    current_user: User = Depends(require_roles(["member"])),
    db=Depends(get_database)
):
    """Member updates their logged exercise progress"""
    progress_oid = to_object_id(progress_id, "progress_id")
    progress = await db.exercise_progress.find_one({"_id": progress_oid})
    if not progress:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Progress log not found"
        )

    # Verify member owns this progress log
    if str(progress["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only update your own progress"
        )

    update_data = {}
    if progress_update.sets is not None:
        update_data["sets"] = progress_update.sets
    if progress_update.reps is not None:
        update_data["reps"] = progress_update.reps
    if progress_update.weight is not None:
        update_data["weight"] = progress_update.weight
    if progress_update.status is not None:
        if progress_update.status not in ["completed", "skipped", "in_progress"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid status. Must be 'completed', 'skipped', or 'in_progress'"
            )
        update_data["status"] = progress_update.status
    if progress_update.notes is not None:
        update_data["notes"] = progress_update.notes

    if update_data:
        await db.exercise_progress.update_one(
            {"_id": progress_oid},
            {"$set": update_data}
        )

    updated_progress = await db.exercise_progress.find_one({"_id": progress_oid})

    return ExerciseProgressResponse(
        id=str(updated_progress["_id"]),
        member_id=str(updated_progress["member_id"]),
        routine_id=str(updated_progress["routine_id"]),
        exercise_id=str(updated_progress["exercise_id"]),
        exercise_name=updated_progress["exercise_name"],
        sets=updated_progress["sets"],
        reps=updated_progress["reps"],
        weight=updated_progress.get("weight"),
        status=updated_progress["status"],
        notes=updated_progress.get("notes"),
        timestamp=updated_progress["timestamp"]
    )


@router.delete("/{progress_id}")
async def delete_exercise_progress(
    progress_id: str,
    current_user: User = Depends(require_roles(["member"])),
    db=Depends(get_database)
):
    """Member deletes their logged exercise progress"""
    progress_oid = to_object_id(progress_id, "progress_id")
    progress = await db.exercise_progress.find_one({"_id": progress_oid})
    if not progress:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Progress log not found"
        )

    # Verify member owns this progress log
    if str(progress["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only delete your own progress"
        )

    await db.exercise_progress.delete_one({"_id": progress_oid})
    return {"message": "Progress log deleted successfully"}
