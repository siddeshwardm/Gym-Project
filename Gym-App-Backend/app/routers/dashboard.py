from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from datetime import datetime, date, timedelta
from typing import List, Dict, Any
from app.core.database import get_database
from app.schemas import AdminDashboardResponse, TrainerDashboardResponse, MemberDashboardResponse, UserCreate
from app.models import User
from app.utils.dependencies import get_current_user
from app.utils.helpers import convert_objectid_to_str

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/admin", response_model=AdminDashboardResponse)
async def get_admin_dashboard(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    total_members = await db.users.count_documents({"role": "member"})
    total_trainers = await db.users.count_documents({"role": "trainer"})

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    today_attendance = await db.attendance.count_documents({
        "timestamp": {"$gte": today_start, "$lte": today_end}
    })

    active_memberships = await db.users.count_documents({
        "role": "member",
        "membership_plan.is_active": True,
        "membership_plan.valid_till": {"$gte": datetime.utcnow()}
    })

    membership_stats = {}
    now = datetime.utcnow()
    for duration in ["monthly", "yearly"]:
        membership_stats[duration] = await db.users.count_documents(
            {
                "role": "member",
                "membership_plan.duration": duration,
                "membership_plan.is_active": True,
                "membership_plan.valid_till": {"$gte": now},
            }
        )

    for tier in ["standard", "premium", "elite"]:
        membership_stats[tier] = await db.users.count_documents(
            {
                "role": "member",
                "membership_plan.tier": tier,
                "membership_plan.is_active": True,
                "membership_plan.valid_till": {"$gte": now},
            }
        )

    recent_activities = []
    recent_attendance = await db.attendance.find().sort("timestamp", -1).limit(5).to_list(length=5)
    for attendance in recent_attendance:
        member = await db.users.find_one({"_id": attendance["member_id"]})
        recent_activities.append({
            "type": "attendance",
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "timestamp": attendance["timestamp"]
        })

    recent_payments = await db.payments.find().sort("created_at", -1).limit(5).to_list(length=5)
    for payment in recent_payments:
        member = None
        member_id = payment.get("member_id")
        if member_id:
            member = await db.users.find_one({"_id": member_id})
        recent_activities.append(
            {
                "type": "payment",
                "member_name": member.get("name", "Unknown") if member else "Unknown",
                "amount": float(payment.get("amount", 0) or 0),
                "status": payment.get("status", ""),
                "timestamp": payment.get("created_at") or payment.get("paid_at"),
            }
        )

    recent_signups = (
        await db.users.find({"role": "member"}).sort("created_at", -1).limit(5).to_list(length=5)
    )
    for member in recent_signups:
        recent_activities.append(
            {
                "type": "signup",
                "member_name": member.get("name", "Unknown"),
                "timestamp": member.get("created_at"),
            }
        )

    # Sort combined activities by timestamp desc and keep a small payload.
    def _ts(item):
        ts = item.get("timestamp")
        return ts if isinstance(ts, datetime) else datetime.min

    recent_activities = sorted(recent_activities, key=_ts, reverse=True)[:10]

    return AdminDashboardResponse(
        total_members=total_members,
        total_trainers=total_trainers,
        today_attendance=today_attendance,
        active_memberships=active_memberships,
        membership_stats=membership_stats,
        recent_activities=recent_activities
    )


@router.get("/trainer/me", response_model=TrainerDashboardResponse)
async def get_my_trainer_dashboard(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    if current_user.role != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Trainer access required"
        )

    trainer_id = str(current_user.id)
    assigned_members = await db.users.find({
        "assigned_trainer": ObjectId(trainer_id)
    }).to_list(length=None)

    assigned_members_data = []
    for member in assigned_members:
        recent_attendance = await db.attendance.find_one(
            {"member_id": member["_id"]},
            sort=[("timestamp", -1)]
        )

        assigned_members_data.append({
            "id": str(member["_id"]),
            "name": member["name"],
            "email": member["email"],
            "membership_plan": member.get("membership_plan"),
            "last_attendance": recent_attendance["timestamp"] if recent_attendance else None
        })

    member_progress = []
    member_ids = [member["_id"] for member in assigned_members]

    total_assigned_workouts = 0
    pending_workouts = 0
    completed_workouts = 0

    for member_id in member_ids:
        # Workouts are tracked in member_workouts; exercise_progress is optional and not used for dashboard summaries
        member_workouts = await db.member_workouts.find({"member_id": member_id}).sort("target_date", -1).to_list(length=None)

        total_workouts = len(member_workouts)
        completed = len([w for w in member_workouts if w.get("status") == "completed"])
        pending = len([w for w in member_workouts if w.get("status") in ["assigned", "in_progress"]])

        total_assigned_workouts += total_workouts
        completed_workouts += completed
        pending_workouts += pending

        member = await db.users.find_one({"_id": member_id})

        # Exercise-level summary from member_workouts.exercises[].status
        exercises_completed = 0
        exercises_in_progress = 0
        exercises_not_started = 0
        for w in member_workouts:
            for ex in w.get("exercises", []):
                st = ex.get("status", "not_started")
                if ex.get("is_completed", False) or st == "completed":
                    exercises_completed += 1
                elif st == "in_progress":
                    exercises_in_progress += 1
                else:
                    exercises_not_started += 1

        recent_workouts = member_workouts[:10]
        member_progress.append({
            "member_id": str(member_id),
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "completed_workouts": completed,
            "recent_progress": [
                {
                    "workout_id": str(w["_id"]),
                    "status": w.get("status", "assigned"),
                    "target_date": w.get("target_date"),
                    "updated_at": w.get("completion_date") or w.get("assigned_date") or w.get("target_date")
                }
                for w in recent_workouts
            ],
            "exercise_summary": {
                "completed": exercises_completed,
                "in_progress": exercises_in_progress,
                "not_started": exercises_not_started
            }
        })

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    today_scheduled_workouts = 0
    if member_ids:
        today_scheduled_workouts = await db.member_workouts.count_documents({
            "member_id": {"$in": member_ids},
            "target_date": {"$gte": today_start, "$lte": today_end},
            "status": {"$in": ["assigned", "in_progress"]}
        })

    completion_rate = 0.0
    if total_assigned_workouts > 0:
        completion_rate = (completed_workouts / total_assigned_workouts) * 100

    return TrainerDashboardResponse(
        trainer_name=current_user.name,
        total_assigned_members=len(assigned_members),
        total_assigned_workouts=total_assigned_workouts,
        pending_workouts=pending_workouts,
        completed_workouts=completed_workouts,
        today_scheduled_workouts=today_scheduled_workouts,
        completion_rate=completion_rate,
        assigned_members=assigned_members_data,
        member_progress=member_progress
    )


@router.get("/trainer/{trainer_id}", response_model=TrainerDashboardResponse)
async def get_trainer_dashboard(
    trainer_id: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    if current_user.role not in ["admin", "trainer"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or trainer access required"
        )

    if current_user.role == "trainer" and str(current_user.id) != trainer_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only view your own dashboard"
        )

    trainer = await db.users.find_one({"_id": ObjectId(trainer_id)})
    if not trainer or trainer["role"] != "trainer":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trainer not found"
        )

    assigned_members = await db.users.find({
        "assigned_trainer": ObjectId(trainer_id)
    }).to_list(length=None)

    assigned_members_data = []
    for member in assigned_members:
        recent_attendance = await db.attendance.find_one(
            {"member_id": member["_id"]},
            sort=[("timestamp", -1)]
        )

        assigned_members_data.append({
            "id": str(member["_id"]),
            "name": member["name"],
            "email": member["email"],
            "membership_plan": member.get("membership_plan"),
            "last_attendance": recent_attendance["timestamp"] if recent_attendance else None
        })

    member_progress = []
    member_ids = [member["_id"] for member in assigned_members]

    total_assigned_workouts = 0
    pending_workouts = 0
    completed_workouts = 0

    for member_id in member_ids:
        progress_logs = await db.exercise_progress.find({
            "member_id": member_id
        }).sort("timestamp", -1).limit(10).to_list(length=10)

        completed = await db.exercise_progress.count_documents({
            "member_id": member_id,
            "status": "completed"
        })

        pending = await db.exercise_progress.count_documents({
            "member_id": member_id,
            "status": "pending"
        })

        total_workouts = await db.exercise_progress.count_documents({
            "member_id": member_id
        })

        total_assigned_workouts += total_workouts
        completed_workouts += completed
        pending_workouts += pending

        member = await db.users.find_one({"_id": member_id})
        # Derive exercise-level summary from member_workouts
        workouts = await db.member_workouts.find({"member_id": member_id}).to_list(length=None)
        exercises_completed = 0
        exercises_in_progress = 0
        exercises_not_started = 0
        for w in workouts:
            for ex in w.get("exercises", []):
                st = ex.get("status", "not_started")
                if ex.get("is_completed", False) or st == "completed":
                    exercises_completed += 1
                elif st == "in_progress":
                    exercises_in_progress += 1
                else:
                    exercises_not_started += 1

        member_progress.append({
            "member_id": str(member_id),
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "completed_workouts": completed,
            "recent_progress": [
                {
                    "workout_id": str(log["workout_id"]),
                    "status": log["status"],
                    "timestamp": log["timestamp"]
                }
                for log in progress_logs
            ],
            "exercise_summary": {
                "completed": exercises_completed,
                "in_progress": exercises_in_progress,
                "not_started": exercises_not_started
            }
        })

    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    today_scheduled_workouts = await db.exercise_progress.count_documents({
        "timestamp": {"$gte": today_start, "$lte": today_end},
        "status": {"$in": ["pending", "in-progress"]}
    })

    completion_rate = 0.0
    if total_assigned_workouts > 0:
        completion_rate = (completed_workouts / total_assigned_workouts) * 100

    return TrainerDashboardResponse(
        trainer_name=current_user.name,
        total_assigned_members=len(assigned_members),
        total_assigned_workouts=total_assigned_workouts,
        pending_workouts=pending_workouts,
        completed_workouts=completed_workouts,
        today_scheduled_workouts=today_scheduled_workouts,
        completion_rate=completion_rate,
        assigned_members=assigned_members_data,
        member_progress=member_progress
    )


@router.get("/member/{member_id}", response_model=MemberDashboardResponse)
async def get_member_dashboard(
    member_id: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    try:
        member_object_id = ObjectId(member_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid member id"
        )

    if current_user.role == "member" and str(current_user.id) != member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only view your own dashboard"
        )

    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": member_object_id})
        if not member or str(member.get("assigned_trainer")) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only view dashboard of assigned members"
            )

    member = await db.users.find_one({"_id": member_object_id})
    if not member or member["role"] != "member":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    total_workouts = await db.member_workouts.count_documents({
        "member_id": member_object_id
    })
    completed_workouts = await db.member_workouts.count_documents({
        "member_id": member_object_id,
        "status": "completed"
    })
    pending_workouts = await db.member_workouts.count_documents({
        "member_id": member_object_id,
        "status": {"$in": ["assigned", "in_progress"]}
    })

    attendance_count = await db.attendance.count_documents({
        "member_id": member_object_id
    })

    membership_plan = member.get("membership_plan")
    membership_status = "inactive"
    membership_valid_till = None

    if membership_plan:
        valid_till = membership_plan.get("valid_till")
        if valid_till and datetime.utcnow() <= valid_till:
            membership_status = "active"
            membership_valid_till = valid_till.isoformat()

    assigned_trainer = None
    trainer_id = member.get("assigned_trainer")
    if trainer_id:
        trainer = await db.users.find_one({"_id": trainer_id})
        if trainer:
            assigned_trainer = {
                "id": str(trainer["_id"]),
                "name": trainer.get("name", "Trainer"),
            }

    completed_dates = await db.member_workouts.find(
        {
            "member_id": member_object_id,
            "status": "completed",
            "completion_date": {"$ne": None},
        },
        {"completion_date": 1}
    ).sort("completion_date", -1).to_list(length=None)

    workout_streak = 0
    if completed_dates:
        remaining_dates = []
        for workout in completed_dates:
            completion_date = workout.get("completion_date")
            if completion_date:
                completion_day = completion_date.date()
                if not remaining_dates or remaining_dates[-1] != completion_day:
                    remaining_dates.append(completion_day)

        expected_day = datetime.utcnow().date()
        for completion_day in remaining_dates:
            if completion_day == expected_day:
                workout_streak += 1
                expected_day = expected_day - timedelta(days=1)
            elif workout_streak == 0 and completion_day == expected_day - timedelta(days=1):
                workout_streak += 1
                expected_day = completion_day - timedelta(days=1)
            else:
                break

    return MemberDashboardResponse(
        member_name=member.get("name", "Member"),
        total_workouts=total_workouts,
        completed_workouts=completed_workouts,
        pending_workouts=pending_workouts,
        current_streak=workout_streak,
        total_attendance=attendance_count,
        membership_status=membership_status,
        membership_valid_till=membership_valid_till,
        assigned_trainer=assigned_trainer
    )


@router.get("/admin/users")
async def get_all_users(
    role: str = None,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Get all users, optionally filtered by role"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    query = {}
    if role:
        query["role"] = role

    users = await db.users.find(query).to_list(length=None)
    
    # Convert ObjectId to string for JSON serialization
    result = []
    for user in users:
        user_dict = convert_objectid_to_str(user)
        result.append(user_dict)
    
    return result


@router.post("/admin/users")
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Create a new user (admin only)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    # Check if email already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Import password hashing function
    from app.core.security import get_password_hash

    new_user = {
        "name": user_data.name,
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "role": user_data.role,
        "phone_number": user_data.phone_number,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "is_deleted": False
    }

    if user_data.assigned_trainer:
        try:
            new_user["assigned_trainer"] = ObjectId(user_data.assigned_trainer)
        except:
            raise HTTPException(status_code=400, detail="Invalid trainer ID")

    result = await db.users.insert_one(new_user)
    new_user["_id"] = result.inserted_id
    
    user_dict = convert_objectid_to_str(new_user)
    return user_dict


@router.get("/admin/users/{user_id}")
async def get_user_profile(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Get a specific user's profile by ID"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    try:
        user_oid = ObjectId(user_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid user ID")

    user = await db.users.find_one({"_id": user_oid})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Convert ObjectId to string for JSON serialization
    user_dict = convert_objectid_to_str(user)
    return user_dict


@router.put("/admin/users/{user_id}")
async def update_user(
    user_id: str,
    user_data: dict,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Update a specific user's information"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    try:
        user_oid = ObjectId(user_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid user ID")

    user = await db.users.find_one({"_id": user_oid})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Only allow updating certain fields
    allowed_fields = {"name", "email", "phone_number", "profile_picture_url", "is_active"}
    update_data = {k: v for k, v in user_data.items() if k in allowed_fields}

    if not update_data:
        raise HTTPException(status_code=400, detail="No valid fields to update")

    result = await db.users.update_one(
        {"_id": user_oid},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")

    # Fetch and return updated user
    updated_user = await db.users.find_one({"_id": user_oid})
    user_dict = convert_objectid_to_str(updated_user)
    return user_dict


@router.put("/admin/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Toggle user active status"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    try:
        user_oid = ObjectId(user_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid user ID")

    user = await db.users.find_one({"_id": user_oid})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_status = not user.get("is_active", True)
    await db.users.update_one(
        {"_id": user_oid},
        {"$set": {"is_active": new_status}}
    )

    return {
        "message": f"User {'activated' if new_status else 'deactivated'}",
        "is_active": new_status
    }


@router.delete("/admin/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Delete a user"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    try:
        user_oid = ObjectId(user_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid user ID")

    result = await db.users.delete_one({"_id": user_oid})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")

    return {"message": "User deleted successfully"}
