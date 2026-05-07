from fastapi import APIRouter, Depends, HTTPException, status, Query, Response
from bson import ObjectId
from typing import List, Optional
from datetime import datetime, timedelta, date
from app.core.database import get_database
import csv
import io
from app.schemas.member_workout import (
    WorkoutAssignRequest, WorkoutSelfAssignRequest, MemberWorkoutResponse,
    WorkoutListResponse, WorkoutUpdateRequest, WorkoutCompleteRequest,
    WorkoutStatusUpdateRequest, CompletedSetCreate, AssignedExerciseResponse,
    CompletedSetResponse, ExerciseUpdateRequest, WeeklyOverviewResponse,
    TodayWorkoutResponse, PendingWorkoutsResponse, CalendarResponse,
    RecommendationsResponse, WorkoutHistoryResponse, WorkoutStatsResponse,
    DailyWorkout, WorkoutSummary, WeeklySummary, PendingWorkoutSummary,
    CalendarDay, StatusSummary, MonthlyStats, WorkoutAnalysis, Recommendation
)
from app.models import User
from app.utils.dependencies import require_role, require_roles

router = APIRouter(prefix="/member-workouts", tags=["Member Workouts"])


def to_object_id(id_str: str, name: str = "id"):
    """Safely convert a string to ObjectId or raise a 400 HTTPException."""
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid {name} format")


# ==================== HELPER FUNCTIONS ====================

def convert_completed_sets(sets_data):
    """Convert completed sets to response format"""
    return [
        CompletedSetResponse(
            set_number=s["set_number"],
            actual_reps=s["actual_reps"],
            actual_weight=s.get("actual_weight"),
            completed_at=s["completed_at"]
        )
        for s in sets_data
    ]


def convert_exercises(exercises_data):
    """Convert exercises to response format"""
    return [
        AssignedExerciseResponse(
            exercise_id=str(ex["exercise_id"]),
            exercise_name=ex["exercise_name"],
            description=ex.get("description"),
            default_sets=ex["default_sets"],
            default_reps=ex["default_reps"],
            default_weight=ex.get("default_weight"),
            completed_sets=convert_completed_sets(ex.get("completed_sets", [])),
            is_completed=ex.get("is_completed", False),
            status=ex.get("status", "not_started"),
            notes=ex.get("notes")
        )
        for ex in exercises_data
    ]


async def get_member_name(db, member_id: ObjectId) -> str:
    """Get member name from user ID"""
    user = await db.users.find_one({"_id": member_id})
    return user["name"] if user else "Unknown"


async def convert_workout_to_response(db, workout: dict, include_member_name=False, include_assigned_by_name=False) -> MemberWorkoutResponse:
    """Convert workout document to response schema"""
    member_name = None
    assigned_by_name = None

    # Validate required fields exist
    required_fields = ["_id", "member_id", "assigned_by", "assignment_type", "assigned_date",
                      "target_date", "category_id", "category_name", "subtype_id", "subtype_name", "status"]
    for field in required_fields:
        if field not in workout:
            raise ValueError(f"Missing required field: {field}")

    if include_member_name and workout.get("member_id"):
        member_name = await get_member_name(db, workout["member_id"])

    if include_assigned_by_name and workout.get("assigned_by"):
        assigned_by_name = await get_member_name(db, workout["assigned_by"])

    return MemberWorkoutResponse(
        workout_id=str(workout["_id"]),
        member_id=str(workout["member_id"]),
        member_name=member_name,
        assigned_by=str(workout["assigned_by"]),
        assigned_by_name=assigned_by_name,
        assignment_type=workout["assignment_type"],
        assigned_date=workout["assigned_date"],
        target_date=workout["target_date"],
        category_id=str(workout["category_id"]),
        category_name=workout["category_name"],
        subtype_id=str(workout["subtype_id"]),
        subtype_name=workout["subtype_name"],
        exercises=convert_exercises(workout.get("exercises", [])),
        status=workout["status"],
        completion_date=workout.get("completion_date"),
        trainer_notes=workout.get("trainer_notes"),
        member_feedback=workout.get("member_feedback")
    )


# ==================== TRAINER ENDPOINTS ====================

async def build_trainer_member_summary(db, member: dict) -> dict:
    recent_attendance = await db.attendance.find_one(
        {"member_id": member["_id"]},
        sort=[("timestamp", -1)]
    )

    total_workouts = await db.member_workouts.count_documents({
        "member_id": member["_id"]
    })
    completed_workouts = await db.member_workouts.count_documents({
        "member_id": member["_id"],
        "status": "completed"
    })

    return {
        "id": str(member["_id"]),
        "name": member.get("name", ""),
        "email": member.get("email", ""),
        "phone_number": member.get("phone_number", ""),
        "last_attendance": recent_attendance["timestamp"] if recent_attendance else None,
        "total_workouts": total_workouts,
        "completed_workouts": completed_workouts,
        "is_active": member.get("is_active", True),
    }

@router.get("/trainer/my-members")
async def get_trainer_members(
    current_user: User = Depends(require_roles(["trainer"])),
    db=Depends(get_database)
):
    """Get list of members assigned to the trainer"""
    trainer_id = ObjectId(str(current_user.id))
    
    members = await db.users.find({
        "assigned_trainer": trainer_id,
        "role": "member"
    }).to_list(length=None)
    
    members_list = []
    for member in members:
        members_list.append(await build_trainer_member_summary(db, member))
    
    return {
        "members": members_list,
        "total": len(members_list)
    }


@router.post("/trainer/add-member")
async def add_member_to_trainer(
    member_email: str = Query(...),
    current_user: User = Depends(require_roles(["trainer"])),
    db=Depends(get_database)
):
    """Add a member to the trainer's list by email"""
    trainer_id = ObjectId(str(current_user.id))
    
    # Find the member
    member = await db.users.find_one({
        "email": member_email.lower(),
        "role": "member"
    })
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with email '{member_email}' not found"
        )
    
    # Check if already assigned
    if member.get("assigned_trainer") == trainer_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Member is already assigned to you"
        )
    
    # Assign member to trainer
    await db.users.update_one(
        {"_id": member["_id"]},
        {"$set": {"assigned_trainer": trainer_id}}
    )

    await db.notifications.insert_one({
        "user_id": member["_id"],
        "message": f"You have been assigned to trainer {current_user.name}.",
        "type": "trainer_assigned",
        "is_read": False,
        "created_at": datetime.utcnow()
    })

    updated_member = await db.users.find_one({"_id": member["_id"]})
    
    return {
        "message": f"Successfully added {member['name']} to your member list",
        "member": await build_trainer_member_summary(db, updated_member)
    }


@router.get("/trainer/member/{member_id}/workouts")
async def get_trainer_member_workouts(
    member_id: str,
    status: Optional[str] = Query(None),
    current_user: User = Depends(require_roles(["trainer"])),
    db=Depends(get_database)
):
    """Get all workouts assigned to a specific member (trainer view)"""
    trainer_id = ObjectId(str(current_user.id))
    
    try:
        member_oid = ObjectId(member_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid member_id format"
        )
    
    # Verify member exists and is assigned to this trainer
    member = await db.users.find_one({"_id": member_oid})
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    
    if member.get("assigned_trainer") != trainer_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Member is not assigned to you"
        )
    
    # Build query for member's workouts
    query = {"member_id": member_oid}
    if status:
        query["status"] = status
    
    # Fetch workouts
    workouts = await db.member_workouts.find(query).sort("target_date", -1).to_list(length=None)
    
    # Convert to response format
    workout_responses = []
    for workout in workouts:
        try:
            workout_responses.append(await convert_workout_to_response(db, workout))
        except Exception as e:
            print(f"Error converting workout {workout['_id']}: {e}")
            continue
    
    # Calculate statistics
    total_workouts = len(workouts)
    completed_count = len([w for w in workouts if w["status"] == "completed"])
    in_progress_count = len([w for w in workouts if w["status"] == "in_progress"])
    assigned_count = len([w for w in workouts if w["status"] == "assigned"])
    
    completion_rate = (completed_count / total_workouts * 100) if total_workouts > 0 else 0
    
    return {
        "statistics": {
            "total_workouts": total_workouts,
            "completed": completed_count,
            "in_progress": in_progress_count,
            "pending": assigned_count,
            "completion_rate": completion_rate
        },
        "workouts": workout_responses
    }


# ==================== ASSIGNMENT ENDPOINTS ====================

@router.post("/assign", response_model=MemberWorkoutResponse)
async def assign_workout(
    request: WorkoutAssignRequest,
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database)
):
    """Trainer/Admin assigns workout to member"""

    # Verify member exists
    member = await db.users.find_one({"_id": ObjectId(request.member_id)})
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    # Verify category and subtype exist
    category = await db.workout_categories.find_one({"_id": ObjectId(request.category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    # Find subtype
    subtype = None
    for st in category.get("subtypes", []):
        if str(st["_id"]) == request.subtype_id:
            subtype = st
            break

    if not subtype:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subtype not found"
        )

    # Check if this subtype is already assigned for the target date
    target_datetime = datetime.combine(request.target_date, datetime.min.time())
    target_end = datetime.combine(request.target_date, datetime.max.time())

    existing_workout = await db.member_workouts.find_one({
        "member_id": ObjectId(request.member_id),
        "subtype_id": ObjectId(request.subtype_id),
        "target_date": {"$gte": target_datetime, "$lte": target_end}
    })

    if existing_workout:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Workout already assigned: {category['name']} → {subtype['name']} is already scheduled for {request.target_date.strftime('%Y-%m-%d')}. Please choose a different subtype or date."
        )

    # Build exercises list from all exercises in the subtype
    exercises = []
    for exercise in subtype.get("exercises", []):
        exercises.append({
            "exercise_id": exercise["_id"],
            "exercise_name": exercise["name"],
            "description": exercise.get("description"),
            "default_sets": exercise.get("default_sets", 2),
            "default_reps": exercise.get("default_reps", 20),
            "default_weight": None,
            "completed_sets": [],
            "is_completed": False,
            "status": "not_started",
            "notes": None
        })

    if not exercises:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No exercises found in this subtype"
        )

    workout_dict = {
        "member_id": ObjectId(request.member_id),
        "assigned_by": ObjectId(str(current_user.id)),
        "assignment_type": "trainer_assigned",
        "assigned_date": datetime.utcnow(),
        "target_date": target_datetime,
        "category_id": ObjectId(request.category_id),
        "category_name": category["name"],
        "subtype_id": ObjectId(request.subtype_id),
        "subtype_name": subtype["name"],
        "exercises": exercises,
        "status": "assigned",
        "completion_date": None,
        "trainer_notes": request.trainer_notes,
        "member_feedback": None
    }

    result = await db.member_workouts.insert_one(workout_dict)
    created_workout = await db.member_workouts.find_one({"_id": result.inserted_id})

    # Create notification for the member
    notification = {
        "user_id": ObjectId(request.member_id),
        "message": f"New workout assigned: {category['name']} - {subtype['name']} for {request.target_date.strftime('%Y-%m-%d')}",
        "type": "workout_assigned",
        "is_read": False,
        "created_at": datetime.utcnow()
    }
    await db.notifications.insert_one(notification)

    return await convert_workout_to_response(db, created_workout, include_member_name=True, include_assigned_by_name=True)


@router.post("/self-assign", response_model=MemberWorkoutResponse)
async def self_assign_workout(
    request: WorkoutSelfAssignRequest,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Member self-assigns workout"""

    # Verify category and subtype exist
    category = await db.workout_categories.find_one({"_id": ObjectId(request.category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    # Find subtype
    subtype = None
    for st in category.get("subtypes", []):
        if str(st["_id"]) == request.subtype_id:
            subtype = st
            break

    if not subtype:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subtype not found"
        )

    # Check if this subtype is already assigned for the target date
    target_datetime = datetime.combine(request.target_date, datetime.min.time())
    target_end = datetime.combine(request.target_date, datetime.max.time())

    existing_workout = await db.member_workouts.find_one({
        "member_id": ObjectId(str(current_user.id)),
        "subtype_id": ObjectId(request.subtype_id),
        "target_date": {"$gte": target_datetime, "$lte": target_end}
    })

    if existing_workout:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Workout already assigned: {category['name']} → {subtype['name']} is already scheduled for {request.target_date.strftime('%Y-%m-%d')}. Please choose a different subtype or date."
        )

    # Build exercises list from all exercises in the subtype
    exercises = []
    for exercise in subtype.get("exercises", []):
        exercises.append({
            "exercise_id": exercise["_id"],
            "exercise_name": exercise["name"],
            "description": exercise.get("description"),
            "default_sets": exercise.get("default_sets", 2),
            "default_reps": exercise.get("default_reps", 20),
            "default_weight": None,
            "completed_sets": [],
            "is_completed": False,
            "status": "not_started",
            "notes": None
        })

    if not exercises:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No exercises found in this subtype"
        )

    workout_dict = {
        "member_id": ObjectId(str(current_user.id)),
        "assigned_by": ObjectId(str(current_user.id)),
        "assignment_type": "self_selected",
        "assigned_date": datetime.utcnow(),
        "target_date": target_datetime,
        "category_id": ObjectId(request.category_id),
        "category_name": category["name"],
        "subtype_id": ObjectId(request.subtype_id),
        "subtype_name": subtype["name"],
        "exercises": exercises,
        "status": "assigned",
        "completion_date": None,
        "trainer_notes": None,
        "member_feedback": None
    }

    result = await db.member_workouts.insert_one(workout_dict)
    created_workout = await db.member_workouts.find_one({"_id": result.inserted_id})

    return await convert_workout_to_response(db, created_workout, include_member_name=True, include_assigned_by_name=True)


@router.put("/{workout_id}/exercise/{exercise_id}", response_model=AssignedExerciseResponse)
async def update_exercise_status(
    workout_id: str,
    exercise_id: str,
    request: ExerciseUpdateRequest,
    current_user: User = Depends(require_roles(["member", "trainer", "admin"])),
    db=Depends(get_database)
):
    """Update status/notes/is_completed for a specific exercise in a workout"""
    try:
        workout_oid = ObjectId(workout_id)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid workout id")

    exercise_oid = None
    try:
        exercise_oid = ObjectId(exercise_id)
    except Exception:
        exercise_oid = None

    workout = await db.member_workouts.find_one({"_id": workout_oid})
    if not workout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found")

    # Access control: members can only update their own workouts
    if current_user.role == "member" and str(workout.get("member_id")) != str(current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Can only update your own workout exercises")

    # Trainers can only update workouts for their assigned members
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": workout.get("member_id")})
        if not member or str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    allowed_statuses = {"not_started", "in_progress", "completed"}
    if request.status is not None and request.status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status. Must be 'not_started', 'in_progress', or 'completed'"
        )

    # Find exercise
    exercises = workout.get("exercises", [])
    found = False
    for ex in exercises:
        ex_id = ex.get("exercise_id")
        if str(ex_id) == exercise_id or (exercise_oid is not None and str(ex_id) == str(exercise_oid)):
            found = True

            if request.is_completed is not None:
                ex["is_completed"] = bool(request.is_completed)
                if ex["is_completed"]:
                    ex["status"] = "completed"
                else:
                    # If user un-completes, fall back to not_started unless they provided an explicit status
                    ex["status"] = request.status or "not_started"

            if request.status is not None:
                ex["status"] = request.status
                if request.status == "completed":
                    ex["is_completed"] = True
                elif request.status in {"not_started", "in_progress"}:
                    ex["is_completed"] = False

            if request.notes is not None:
                ex["notes"] = request.notes
            break

    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise not found in workout")

    # Update workout status based on exercises
    all_completed = all([e.get("is_completed", False) for e in exercises])
    any_in_progress = any([e.get("status") == "in_progress" or e.get("is_completed", False) for e in exercises])

    new_workout_status = "assigned"
    completion_date = workout.get("completion_date")
    if all_completed:
        new_workout_status = "completed"
        completion_date = datetime.utcnow()
    elif any_in_progress:
        new_workout_status = "in_progress"
        completion_date = None

    await db.member_workouts.update_one({"_id": workout_oid}, {"$set": {"exercises": exercises, "status": new_workout_status, "completion_date": completion_date}})

    # Return updated exercise
    updated_ex = next(
        (
            e for e in exercises
            if str(e.get("exercise_id")) == exercise_id or (exercise_oid is not None and str(e.get("exercise_id")) == str(exercise_oid))
        ),
        None
    )
    return AssignedExerciseResponse(
        exercise_id=str(updated_ex.get("exercise_id")),
        exercise_name=updated_ex.get("exercise_name"),
        description=updated_ex.get("description"),
        default_sets=updated_ex.get("default_sets"),
        default_reps=updated_ex.get("default_reps"),
        default_weight=updated_ex.get("default_weight"),
        completed_sets=convert_completed_sets(updated_ex.get("completed_sets", [])),
        is_completed=updated_ex.get("is_completed", False),
        status=updated_ex.get("status", "not_started"),
        notes=updated_ex.get("notes")
    )


@router.get("/my-workouts", response_model=WorkoutListResponse)
async def get_my_workouts(
    status_filter: Optional[str] = Query(None, alias="status"),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    assignment_type: Optional[str] = Query(None),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get member's workouts with optional filters"""

    # Build query
    query = {}

    # Access control
    if current_user.role == "member":
        query["member_id"] = ObjectId(str(current_user.id))
    elif current_user.role == "trainer":
        # Trainer sees workouts of their assigned members
        members = await db.users.find({"assigned_trainer": ObjectId(str(current_user.id))}).to_list(length=None)
        member_ids = [m["_id"] for m in members]
        query["member_id"] = {"$in": member_ids}
    # Admin sees all (no filter)

    # Apply filters
    if status_filter:
        query["status"] = status_filter

    if date_from or date_to:
        date_query = {}
        if date_from:
            date_query["$gte"] = datetime.combine(date_from, datetime.min.time())
        if date_to:
            date_query["$lte"] = datetime.combine(date_to, datetime.max.time())
        query["target_date"] = date_query

    if assignment_type:
        query["assignment_type"] = assignment_type

    # Fetch workouts
    workouts = await db.member_workouts.find(query).sort("target_date", -1).to_list(length=None)

    # Convert to response
    workout_responses = []
    for workout in workouts:
        workout_responses.append(
            await convert_workout_to_response(db, workout, include_member_name=True, include_assigned_by_name=True)
        )

    return WorkoutListResponse(
        workouts=workout_responses,
        total=len(workout_responses)
    )


@router.get("/today", response_model=TodayWorkoutResponse)
async def get_today_workout(
    member_id: Optional[str] = Query(None),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get today's scheduled workout(s)"""

    # Determine target member
    target_member_id = None
    if current_user.role == "member":
        target_member_id = ObjectId(str(current_user.id))
    elif member_id:
        target_member_id = ObjectId(member_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="member_id required for trainer/admin"
        )

    # Access control for trainer
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_id})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    # Get today's workouts
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    workouts = await db.member_workouts.find({
        "member_id": target_member_id,
        "target_date": {"$gte": today_start, "$lte": today_end}
    }).to_list(length=None)

    # Get member name
    member_name = await get_member_name(db, target_member_id)

    # Convert to responses
    workout_responses = []
    for workout in workouts:
        workout_responses.append(
            await convert_workout_to_response(db, workout, include_assigned_by_name=True)
        )

    # Generate suggestion
    suggestion = None
    if workout_responses:
        pending_count = len([w for w in workouts if w["status"] in ["assigned", "in_progress"]])
        if pending_count > 0:
            workout_names = [f"{w['category_name']} → {w['subtype_name']}" for w in workouts if w["status"] in ["assigned", "in_progress"]]
            suggestion = f"You have {pending_count} pending workout(s) for today: {', '.join(workout_names)}"

    return TodayWorkoutResponse(
        date=today.isoformat(),
        member_id=str(target_member_id),
        member_name=member_name,
        workouts=workout_responses,
        has_workouts=len(workouts) > 0,
        suggestion=suggestion
    )



# ==================== OVERVIEW & PLANNING ENDPOINTS ====================

@router.get("/weekly-overview", response_model=WeeklyOverviewResponse)
async def get_weekly_overview(
    member_id: Optional[str] = Query(None),
    week_offset: int = Query(0),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get 7-day workout overview"""

    # Determine target member
    target_member_id = None
    if current_user.role == "member":
        target_member_id = ObjectId(str(current_user.id))
    elif member_id:
        target_member_id = ObjectId(member_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="member_id required for trainer/admin"
        )

    # Access control for trainer
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_id})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    # Calculate week range
    today = datetime.utcnow().date()
    week_start = today - timedelta(days=today.weekday()) + timedelta(weeks=week_offset)
    week_end = week_start + timedelta(days=6)

    week_start_dt = datetime.combine(week_start, datetime.min.time())
    week_end_dt = datetime.combine(week_end, datetime.max.time())

    # Fetch workouts for the week
    workouts = await db.member_workouts.find({
        "member_id": target_member_id,
        "target_date": {"$gte": week_start_dt, "$lte": week_end_dt}
    }).to_list(length=None)

    # Get member name
    member_name = await get_member_name(db, target_member_id)

    # Calculate summary
    summary = WeeklySummary(
        total_assigned=len(workouts),
        completed=len([w for w in workouts if w["status"] == "completed"]),
        in_progress=len([w for w in workouts if w["status"] == "in_progress"]),
        pending=len([w for w in workouts if w["status"] == "assigned"])
    )

    # Build daily workouts
    daily_workouts = []
    for day_offset in range(7):
        current_day = week_start + timedelta(days=day_offset)
        current_day_dt = datetime.combine(current_day, datetime.min.time())

        day_workouts = [
            w for w in workouts
            if w.get("target_date") and w["target_date"].date() == current_day
        ]

        workout_summaries = []
        for w in day_workouts:
            completed_exercises = len([ex for ex in w.get("exercises", []) if ex.get("is_completed", False)])
            workout_summaries.append(WorkoutSummary(
                workout_id=str(w["_id"]),
                category_name=w["category_name"],
                subtype_name=w["subtype_name"],
                status=w["status"],
                assignment_type=w["assignment_type"],
                exercise_count=len(w.get("exercises", [])),
                completed_exercises=completed_exercises,
                completion_date=w.get("completion_date")
            ))

        daily_workouts.append(DailyWorkout(
            date=current_day.isoformat(),
            workouts=workout_summaries
        ))

    return WeeklyOverviewResponse(
        week_start=week_start.isoformat(),
        week_end=week_end.isoformat(),
        member_id=str(target_member_id),
        member_name=member_name,
        summary=summary,
        daily_workouts=daily_workouts
    )




@router.get("/pending", response_model=PendingWorkoutsResponse)
async def get_pending_workouts(
    member_id: Optional[str] = Query(None),
    overdue_only: bool = Query(False),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get all pending and in-progress workouts"""

    # Determine target member
    target_member_id = None
    if current_user.role == "member":
        target_member_id = ObjectId(str(current_user.id))
    elif member_id:
        target_member_id = ObjectId(member_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="member_id required for trainer/admin"
        )

    # Access control for trainer
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_id})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    # Get member name
    member_name = await get_member_name(db, target_member_id)

    # Fetch workouts
    query = {
        "member_id": target_member_id,
        "status": {"$in": ["assigned", "in_progress"]}
    }

    workouts = await db.member_workouts.find(query).sort("target_date", 1).to_list(length=None)

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    overdue_workouts = []
    today_workouts = []
    upcoming_workouts = []
    in_progress_workouts = []

    for w in workouts:
        target_date = w["target_date"].date()
        days_diff = (target_date - today).days

        summary = PendingWorkoutSummary(
            workout_id=str(w["_id"]),
            target_date=target_date,
            category_name=w["category_name"],
            subtype_name=w["subtype_name"],
            status=w["status"],
            assignment_type=w["assignment_type"]
        )

        # Categorize
        if w["status"] == "in_progress":
            summary.exercise_count = len(w.get("exercises", []))
            summary.completed_exercises = len([ex for ex in w.get("exercises", []) if ex.get("is_completed", False)])
            in_progress_workouts.append(summary)
        elif target_date < today:
            summary.days_overdue = abs(days_diff)
            overdue_workouts.append(summary)
        elif target_date == today:
            today_workouts.append(summary)
        else:
            summary.days_until = days_diff
            upcoming_workouts.append(summary)

    return PendingWorkoutsResponse(
        member_id=str(target_member_id),
        member_name=member_name,
        overdue_workouts=overdue_workouts,
        today_workouts=today_workouts,
        upcoming_workouts=upcoming_workouts,
        in_progress_workouts=in_progress_workouts
    )


@router.get("/calendar", response_model=CalendarResponse)
async def get_calendar(
    member_id: Optional[str] = Query(None),
    month: str = Query(..., description="Format: YYYY-MM"),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get calendar view of workouts for entire month"""

    # Determine target member
    target_member_id = None
    if current_user.role == "member":
        target_member_id = ObjectId(str(current_user.id))
    elif member_id:
        target_member_id = ObjectId(member_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="member_id required for trainer/admin"
        )

    # Access control for trainer
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_id})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    # Parse month
    try:
        year, month_num = map(int, month.split("-"))
        month_start = datetime(year, month_num, 1)

        # Get last day of month
        if month_num == 12:
            month_end = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            month_end = datetime(year, month_num + 1, 1) - timedelta(days=1)

        month_end = datetime.combine(month_end.date(), datetime.max.time())
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid month format. Use YYYY-MM"
        )

    # Get member name
    member_name = await get_member_name(db, target_member_id)

    # Fetch workouts for the month
    workouts = await db.member_workouts.find({
        "member_id": target_member_id,
        "target_date": {"$gte": month_start, "$lte": month_end}
    }).to_list(length=None)

    # Build calendar
    calendar = []
    monthly_stats = {
        "total_workouts": 0,
        "completed": 0,
        "in_progress": 0,
        "pending": 0,
        "rest_days": 0
    }

    current_date = month_start.date()
    while current_date <= month_end.date():
        day_workouts = [
            w for w in workouts
            if w["target_date"].date() == current_date
        ]

        workout_count = len(day_workouts)
        status_summary = None
        workouts_summary = []

        if workout_count > 0:
            status_counts = {"completed": 0, "in_progress": 0, "assigned": 0}
            for w in day_workouts:
                status_counts[w["status"]] += 1
                workouts_summary.append(
                    f"{w['category_name']} → {w['subtype_name']} ({w['status']})"
                )

            status_summary = StatusSummary(**status_counts)
            monthly_stats["total_workouts"] += workout_count
            monthly_stats["completed"] += status_counts["completed"]
            monthly_stats["in_progress"] += status_counts["in_progress"]
            monthly_stats["pending"] += status_counts["assigned"]
        else:
            monthly_stats["rest_days"] += 1

        calendar.append(CalendarDay(
            date=current_date.isoformat(),
            workout_count=workout_count,
            status_summary=status_summary,
            workouts_summary=workouts_summary
        ))

        current_date += timedelta(days=1)

    return CalendarResponse(
        month=month,
        member_id=str(target_member_id),
        member_name=member_name,
        calendar=calendar,
        monthly_stats=MonthlyStats(**monthly_stats)
    )


@router.get("/recommendations", response_model=RecommendationsResponse)
async def get_recommendations(
    member_id: Optional[str] = Query(None),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get smart workout recommendations based on history"""

    # Determine target member
    target_member_id = None
    if current_user.role == "member":
        target_member_id = ObjectId(str(current_user.id))
    elif member_id:
        target_member_id = ObjectId(member_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="member_id required for trainer/admin"
        )

    # Access control for trainer
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_id})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    # Get member name
    member_name = await get_member_name(db, target_member_id)

    # Fetch last 7 days completed workouts
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_workouts = await db.member_workouts.find({
        "member_id": target_member_id,
        "status": "completed",
        "completion_date": {"$gte": seven_days_ago}
    }).to_list(length=None)

    # Analyze
    last_7_days_completed = [
        f"{w['category_name']} → {w['subtype_name']}"
        for w in recent_workouts
    ]

    # Get all categories
    all_categories = await db.workout_categories.find().to_list(length=None)

    # Build category map
    category_subtype_map = {}
    for cat in all_categories:
        for subtype in cat.get("subtypes", []):
            key = f"{cat['name']} → {subtype['name']}"
            category_subtype_map[key] = {
                "category": cat['name'],
                "subtype": subtype['name'],
                "category_id": str(cat['_id']),
                "subtype_id": str(subtype['_id'])
            }

    # Find not trained
    trained_set = set(last_7_days_completed)
    all_possible = set(category_subtype_map.keys())
    not_trained = list(all_possible - trained_set)

    # Count categories
    from collections import Counter
    category_counts = Counter([w['category_name'] for w in recent_workouts])
    most_trained = category_counts.most_common(1)[0][0] if category_counts else None
    least_trained = category_counts.most_common()[-1][0] if len(category_counts) > 1 else None

    # Get all unique categories trained
    trained_categories = set([w['category_name'] for w in recent_workouts])
    all_category_names = set([cat['name'] for cat in all_categories])
    not_trained_categories = list(all_category_names - trained_categories)

    # Build recommendations
    recommendations = []

    # Fetch last workout for each not-trained combination
    for nt_combo in not_trained[:5]:  # Top 5 recommendations
        last_workout = await db.member_workouts.find_one({
            "member_id": target_member_id,
            "category_name": category_subtype_map[nt_combo]["category"],
            "subtype_name": category_subtype_map[nt_combo]["subtype"],
            "status": "completed"
        }, sort=[("completion_date", -1)])

        reason = "Not trained in last 7 days"
        last_trained_date = None
        days_since = None

        if last_workout and last_workout.get("completion_date"):
            last_trained_date = last_workout["completion_date"].date().isoformat()
            days_since = (datetime.utcnow().date() - last_workout["completion_date"].date()).days
            reason = f"Not trained in last {days_since} days"

        recommendations.append(Recommendation(
            category_name=category_subtype_map[nt_combo]["category"],
            subtype_name=category_subtype_map[nt_combo]["subtype"],
            reason=reason,
            last_trained=last_trained_date,
            days_since=days_since
        ))

    # Rest day recommendation
    rest_day_recommendation = len(recent_workouts) >= 6

    # Generate message
    if len(recent_workouts) == 0:
        message = "No workouts completed in the last 7 days. Time to get started!"
    elif rest_day_recommendation:
        message = f"You've completed {len(recent_workouts)} workouts in last 7 days. Consider taking a rest day."
    elif recommendations:
        top_rec = recommendations[0]
        message = f"You've completed {len(recent_workouts)} workouts in last 7 days. Consider training {top_rec.category_name} or {recommendations[1].category_name if len(recommendations) > 1 else 'other muscle groups'} next."
    else:
        message = f"Great work! You've completed {len(recent_workouts)} workouts in last 7 days."

    return RecommendationsResponse(
        member_id=str(target_member_id),
        member_name=member_name,
        analysis=WorkoutAnalysis(
            last_7_days_completed=last_7_days_completed,
            not_trained_categories=not_trained_categories,
            most_trained_category=most_trained,
            least_trained_category=least_trained
        ),
        recommendations=recommendations,
        rest_day_recommendation=rest_day_recommendation,
        message=message
    )


# ==================== HISTORY & ANALYTICS ENDPOINTS ====================

@router.get("/history", response_model=WorkoutHistoryResponse)
async def get_workout_history(
    member_id: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get workout history with pagination"""

    # Determine target member
    target_member_id = None
    if current_user.role == "member":
        target_member_id = ObjectId(str(current_user.id))
    elif member_id:
        target_member_id = ObjectId(member_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="member_id required for trainer/admin"
        )

    # Access control for trainer
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_id})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    # Fetch completed workouts
    query = {
        "member_id": target_member_id,
        "status": "completed"
    }

    total = await db.member_workouts.count_documents(query)
    workouts = await db.member_workouts.find(query).sort("completion_date", -1).skip(offset).limit(limit).to_list(length=None)

    # Convert to responses
    workout_responses = []
    for workout in workouts:
        workout_responses.append(
            await convert_workout_to_response(db, workout, include_member_name=True, include_assigned_by_name=True)
        )

    return WorkoutHistoryResponse(
        workouts=workout_responses,
        total=total,
        limit=limit,
        offset=offset
    )


@router.get("/stats", response_model=WorkoutStatsResponse)
async def get_workout_stats(
    member_id: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get workout statistics"""

    # Determine target member
    target_member_id = None
    if current_user.role == "member":
        target_member_id = ObjectId(str(current_user.id))
    elif member_id:
        target_member_id = ObjectId(member_id)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="member_id required for trainer/admin"
        )

    # Access control for trainer
    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": target_member_id})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    # Get member name
    member_name = await get_member_name(db, target_member_id)

    # Build query
    query = {"member_id": target_member_id}

    if date_from or date_to:
        date_query = {}
        if date_from:
            date_query["$gte"] = datetime.combine(date_from, datetime.min.time())
        if date_to:
            date_query["$lte"] = datetime.combine(date_to, datetime.max.time())
        query["target_date"] = date_query

    # Fetch all workouts
    all_workouts = await db.member_workouts.find(query).to_list(length=None)

    # Calculate stats
    total_workouts = len(all_workouts)
    completed_workouts = len([w for w in all_workouts if w["status"] == "completed"])
    in_progress = len([w for w in all_workouts if w["status"] == "in_progress"])
    assigned = len([w for w in all_workouts if w["status"] == "assigned"])

    # Total exercises completed
    total_exercises_completed = sum([
        len([ex for ex in w.get("exercises", []) if ex.get("is_completed", False)])
        for w in all_workouts
    ])

    # Average sets per workout
    total_sets = sum([
        sum([len(ex.get("completed_sets", [])) for ex in w.get("exercises", [])])
        for w in all_workouts if w["status"] == "completed"
    ])
    average_sets_per_workout = total_sets / completed_workouts if completed_workouts > 0 else 0

    # Category breakdown
    from collections import Counter
    category_counts = Counter([w["category_name"] for w in all_workouts if w["status"] == "completed"])
    most_trained_category = category_counts.most_common(1)[0][0] if category_counts else None
    least_trained_category = category_counts.most_common()[-1][0] if len(category_counts) > 1 else None

    # Workout streak
    completed_by_date = sorted([
        w for w in all_workouts if w["status"] == "completed"
    ], key=lambda x: x["completion_date"], reverse=True)

    workout_streak = 0
    if completed_by_date:
        current_date = datetime.utcnow().date()
        for w in completed_by_date:
            completion_date = w["completion_date"].date()
            if (current_date - completion_date).days <= 1:
                workout_streak += 1
                current_date = completion_date
            else:
                break

    return WorkoutStatsResponse(
        member_id=str(target_member_id),
        member_name=member_name,
        date_from=date_from.isoformat() if date_from else None,
        date_to=date_to.isoformat() if date_to else None,
        total_workouts=total_workouts,
        completed_workouts=completed_workouts,
        in_progress=in_progress,
        assigned=assigned,
        total_exercises_completed=total_exercises_completed,
        average_sets_per_workout=round(average_sets_per_workout, 2),
        most_trained_category=most_trained_category,
        least_trained_category=least_trained_category,
        workout_streak=workout_streak,
        category_breakdown=dict(category_counts)
    )


@router.get("/assignments", response_model=WorkoutListResponse)
async def get_assignments(
    member_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    assigned_by_me: bool = Query(False),
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database)
):
    """Trainer/Admin view all workout assignments"""

    query = {}

    # Filter by member
    if member_id:
        try:
            query["member_id"] = ObjectId(member_id)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid member_id format"
            )

    # Filter by assigned_by for trainers
    if assigned_by_me and current_user.role == "trainer":
        query["assigned_by"] = ObjectId(str(current_user.id))
    elif current_user.role == "trainer":
        # Trainers see workouts of their assigned members
        members = await db.users.find({"assigned_trainer": ObjectId(str(current_user.id))}).to_list(length=None)
        member_ids = [m["_id"] for m in members]
        if "member_id" not in query:
            query["member_id"] = {"$in": member_ids}

    # Filter by status
    if status_filter:
        query["status"] = status_filter

    # Fetch workouts
    workouts = await db.member_workouts.find(query).sort("target_date", -1).to_list(length=None)

    # Convert to responses
    workout_responses = []
    for workout in workouts:
        try:
            workout_responses.append(
                await convert_workout_to_response(db, workout, include_member_name=True, include_assigned_by_name=True)
            )
        except Exception as e:
            # Skip workouts that fail to convert (e.g., missing required fields)
            print(f"Warning: Failed to convert workout {workout.get('_id')}: {e}")
            continue

    return WorkoutListResponse(
        workouts=workout_responses,
        total=len(workout_responses)
    )

@router.get("/{workout_id}", response_model=MemberWorkoutResponse)
async def get_workout(
    workout_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get specific workout details"""

    workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Access control
    if current_user.role == "member" and str(workout["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    if current_user.role == "trainer":
        # Check if member is assigned to this trainer
        member = await db.users.find_one({"_id": workout["member_id"]})
        if member and str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

    return await convert_workout_to_response(db, workout, include_member_name=True, include_assigned_by_name=True)


@router.put("/{workout_id}", response_model=MemberWorkoutResponse)
async def update_workout(
    workout_id: str,
    request: WorkoutUpdateRequest,
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database)
):
    """Update workout assignment (trainer/admin only)"""

    workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Only assigned trainer or admin can update
    if current_user.role == "trainer" and str(workout["assigned_by"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the assigning trainer can update this workout"
        )

    update_data = {}

    if request.target_date:
        update_data["target_date"] = datetime.combine(request.target_date, datetime.min.time())

    if request.trainer_notes is not None:
        update_data["trainer_notes"] = request.trainer_notes

    if update_data:
        await db.member_workouts.update_one(
            {"_id": to_object_id(workout_id, "workout_id")},
            {"$set": update_data}
        )

    updated_workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    return await convert_workout_to_response(db, updated_workout, include_member_name=True, include_assigned_by_name=True)

# ==================== NOTIFICATIONS & EXPORT ====================

@router.get("/notifications", response_model=List[dict])
async def get_my_notifications(
    unread_only: bool = Query(False),
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Get member notifications (e.g., when a trainer assigns a workout)"""
    query = {"user_id": ObjectId(str(current_user.id))}
    if unread_only:
        query["is_read"] = False

    notifications = await db.notifications.find(query).sort("created_at", -1).to_list(length=50)
    
    for n in notifications:
        n["id"] = str(n.pop("_id"))
        n["user_id"] = str(n["user_id"])
    
    return notifications

@router.put("/notifications/mark-read")
async def mark_notifications_read(
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Mark all notifications as read"""
    await db.notifications.update_many(
        {"user_id": ObjectId(str(current_user.id)), "is_read": False},
        {"$set": {"is_read": True}}
    )
    return {"message": "Notifications marked as read"}

@router.get("/export/csv")
async def export_workout_history(
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Export workout history to CSV for external analysis"""
    workouts = await db.member_workouts.find(
        {"member_id": ObjectId(str(current_user.id)), "status": "completed"}
    ).sort("completion_date", -1).to_list(length=None)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Category", "Subtype", "Exercises Completed", "Trainer Notes", "My Feedback"])

    for w in workouts:
        writer.writerow([
            w.get("completion_date", w["target_date"]).strftime("%Y-%m-%d"),
            w["category_name"],
            w["subtype_name"],
            len([ex for ex in w.get("exercises", []) if ex.get("is_completed")]),
            w.get("trainer_notes", ""),
            w.get("member_feedback", "")
        ])

    response = Response(content=output.getvalue(), media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename=workout_history_{current_user.name}.csv"
    return response


@router.delete("/{workout_id}")
async def delete_workout(
    workout_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Delete workout assignment"""

    workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Access control
    can_delete = False

    if current_user.role == "admin":
        can_delete = True
    elif current_user.role == "trainer" and str(workout["assigned_by"]) == str(current_user.id):
        can_delete = True
    elif current_user.role == "member" and workout["assignment_type"] == "self_selected" and str(workout["member_id"]) == str(current_user.id):
        can_delete = True

    if not can_delete:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    await db.member_workouts.delete_one({"_id": to_object_id(workout_id, "workout_id")})
    return {"message": "Workout deleted successfully"}


# ==================== EXERCISE TRACKING ENDPOINTS ====================

@router.post("/{workout_id}/exercise/{exercise_id}/set")
async def log_completed_set(
    workout_id: str,
    exercise_id: str,
    request: CompletedSetCreate,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """
    Member logs completed set(s) for an exercise.

    Supports two modes:
    1. Single set: {"actual_reps": 10, "actual_weight": 25}
       - Auto-increments to next set number (1st call = set 1, 2nd call = set 2, etc.)
    2. Bulk sets: {"actual_reps": [10, 12, 10], "actual_weight": 25}
       - Creates multiple sets with sequential numbers
       - All sets use the same weight (if provided)
    """

    workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Access control
    if str(workout["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Find exercise
    exercise_index = -1
    for idx, ex in enumerate(workout.get("exercises", [])):
        if str(ex["exercise_id"]) == exercise_id:
            exercise_index = idx
            break

    if exercise_index == -1:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found in workout"
        )

    # Get existing completed sets to determine starting set number
    existing_sets = workout["exercises"][exercise_index].get("completed_sets", [])
    next_set_number = len(existing_sets) + 1

    # Determine if single or bulk logging
    reps_list = []
    if isinstance(request.actual_reps, list):
        # Bulk mode: multiple sets
        reps_list = request.actual_reps
        if not reps_list:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reps list cannot be empty"
            )
    else:
        # Single mode: one set
        reps_list = [request.actual_reps]

    # Create completed sets with auto-incremented set numbers
    completed_sets = []
    current_time = datetime.utcnow()

    for i, reps in enumerate(reps_list):
        completed_set = {
            "set_number": next_set_number + i,
            "actual_reps": reps,
            "actual_weight": request.actual_weight,
            "completed_at": current_time
        }
        completed_sets.append(completed_set)

    # Update exercise with all new sets
    await db.member_workouts.update_one(
        {"_id": to_object_id(workout_id, "workout_id")},
        {
            "$push": {f"exercises.{exercise_index}.completed_sets": {"$each": completed_sets}},
            "$set": {"status": "in_progress"}
        }
    )

    updated_workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    updated_exercise = updated_workout["exercises"][exercise_index]

    sets_logged_msg = f"{len(completed_sets)} set(s)" if len(completed_sets) > 1 else "Set"

    return {
        "message": f"{sets_logged_msg} logged successfully",
        "sets_logged": len(completed_sets),
        "set_numbers": [s["set_number"] for s in completed_sets],
        "exercise": AssignedExerciseResponse(
            exercise_id=str(updated_exercise["exercise_id"]),
            exercise_name=updated_exercise["exercise_name"],
            description=updated_exercise.get("description"),
            default_sets=updated_exercise["default_sets"],
            default_reps=updated_exercise["default_reps"],
            default_weight=updated_exercise.get("default_weight"),
            completed_sets=convert_completed_sets(updated_exercise.get("completed_sets", [])),
            is_completed=updated_exercise.get("is_completed", False),
            notes=updated_exercise.get("notes")
        )
    }


@router.put("/{workout_id}/exercise/{exercise_id}")
async def update_exercise(
    workout_id: str,
    exercise_id: str,
    request: ExerciseUpdateRequest,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Member updates exercise details"""

    workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Access control
    if str(workout["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Find exercise
    exercise_index = -1
    for idx, ex in enumerate(workout.get("exercises", [])):
        if str(ex["exercise_id"]) == exercise_id:
            exercise_index = idx
            break

    if exercise_index == -1:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found in workout"
        )

    # Build update
    update_fields = {}
    if request.is_completed is not None:
        update_fields[f"exercises.{exercise_index}.is_completed"] = request.is_completed
    if request.notes is not None:
        update_fields[f"exercises.{exercise_index}.notes"] = request.notes

    if update_fields:
        await db.member_workouts.update_one(
            {"_id": ObjectId(workout_id)},
            {"$set": update_fields}
        )

    updated_workout = await db.member_workouts.find_one({"_id": ObjectId(workout_id)})
    updated_exercise = updated_workout["exercises"][exercise_index]

    return {
        "message": "Exercise updated successfully",
        "exercise": AssignedExerciseResponse(
            exercise_id=str(updated_exercise["exercise_id"]),
            exercise_name=updated_exercise["exercise_name"],
            description=updated_exercise.get("description"),
            default_sets=updated_exercise["default_sets"],
            default_reps=updated_exercise["default_reps"],
            default_weight=updated_exercise.get("default_weight"),
            completed_sets=convert_completed_sets(updated_exercise.get("completed_sets", [])),
            is_completed=updated_exercise.get("is_completed", False),
            notes=updated_exercise.get("notes")
        )
    }


@router.delete("/{workout_id}/exercise/{exercise_id}/set/{set_number}")
async def delete_set(
    workout_id: str,
    exercise_id: str,
    set_number: int,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Member deletes a logged set"""

    workout = await db.member_workouts.find_one({"_id": ObjectId(workout_id)})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Access control
    if str(workout["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Find exercise
    exercise_index = -1
    for idx, ex in enumerate(workout.get("exercises", [])):
        if str(ex["exercise_id"]) == exercise_id:
            exercise_index = idx
            break

    if exercise_index == -1:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found in workout"
        )

    # Remove set
    await db.member_workouts.update_one(
        {"_id": to_object_id(workout_id, "workout_id")},
        {"$pull": {f"exercises.{exercise_index}.completed_sets": {"set_number": set_number}}}
    )

    return {"message": "Set deleted successfully"}


@router.put("/{workout_id}/complete")
async def complete_workout(
    workout_id: str,
    request: WorkoutCompleteRequest,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    """Member marks workout as completed"""

    workout = await db.member_workouts.find_one({"_id": ObjectId(workout_id)})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Access control
    if str(workout["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Mark all exercises as completed
    update_data = {
        "status": "completed",
        "completion_date": datetime.utcnow(),
        "member_feedback": request.member_feedback
    }

    # Mark all exercises as completed
    for idx in range(len(workout.get("exercises", []))):
        update_data[f"exercises.{idx}.is_completed"] = True

    await db.member_workouts.update_one(
        {"_id": to_object_id(workout_id, "workout_id")},
        {"$set": update_data}
    )

    updated_workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    return await convert_workout_to_response(db, updated_workout, include_member_name=True, include_assigned_by_name=True)


@router.put("/{workout_id}/status")
async def update_workout_status(
    workout_id: str,
    request: WorkoutStatusUpdateRequest,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Update workout status"""

    workout = await db.member_workouts.find_one({"_id": ObjectId(workout_id)})
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    # Access control
    if current_user.role == "member" and str(workout["member_id"]) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Validate status
    if request.status not in ["assigned", "in_progress", "completed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )

    update_data = {"status": request.status}

    # Set completion date if completing
    if request.status == "completed" and not workout.get("completion_date"):
        update_data["completion_date"] = datetime.utcnow()

    await db.member_workouts.update_one(
        {"_id": to_object_id(workout_id, "workout_id")},
        {"$set": update_data}
    )

    updated_workout = await db.member_workouts.find_one({"_id": to_object_id(workout_id, "workout_id")})
    return await convert_workout_to_response(db, updated_workout, include_member_name=True, include_assigned_by_name=True)
