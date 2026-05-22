from fastapi import APIRouter, Depends, HTTPException, status, Query
from bson import ObjectId
from datetime import datetime, date, timedelta, timezone
from typing import List, Dict, Any
from app.core.database import get_database
from app.schemas import AdminDashboardResponse, TrainerDashboardResponse, MemberDashboardResponse, UserCreate
from app.models import User
from app.utils.dependencies import get_current_user
from app.utils.helpers import convert_objectid_to_str

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

async def calculate_workout_streak(db, member_id: ObjectId) -> int:
    """Calculates daily workout streak based on completed workouts and progress logs"""
    # Get dates from completed high-level workouts
    workout_dates = await db.member_workouts.distinct(
        "completion_date", 
        {"member_id": member_id, "status": "completed", "completion_date": {"$ne": None}}
    )
    
    # Get dates from granular exercise progress logs
    progress_dates = await db.exercise_progress.distinct(
        "timestamp",
        {"member_id": member_id}
    )
    
    # Combine and normalize to unique dates (ignoring time)
    all_activity_dates = set()
    for dt in workout_dates + progress_dates:
        if isinstance(dt, datetime):
            all_activity_dates.add(dt.date())
        elif isinstance(dt, str):
            try:
                all_activity_dates.add(datetime.fromisoformat(dt.replace('Z', '+00:00')).date())
            except: continue
            
    if not all_activity_dates:
        return 0
        
    sorted_dates = sorted(list(all_activity_dates), reverse=True)
    today = datetime.now(timezone.utc).date()
    
    # If the most recent activity is older than yesterday, the streak is broken
    if sorted_dates[0] < today - timedelta(days=1):
        return 0
        
    streak = 0
    current_check = sorted_dates[0] # Start from the most recent workout
    for d in sorted_dates:
        if d == current_check:
            streak += 1
            current_check -= timedelta(days=1)
        else:
            break
    return streak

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

    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    today = now_utc.date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    today_attendance = await db.attendance.count_documents({
        "timestamp": {"$gte": today_start, "$lte": today_end}
    })

    active_memberships = await db.users.count_documents({
        "role": "member",
        "membership_plan": {"$exists": True},
        "membership_plan.is_active": True,
        "membership_plan.valid_till": {"$gte": now_utc}
    })

    membership_stats = {}
    for tier in ["standard", "pro", "elite"]:
        count = await db.users.count_documents({
            "role": "member",
            "membership_plan.tier": tier,
            "membership_plan.is_active": True,
            "membership_plan.valid_till": {"$gte": now_utc}
        })
        membership_stats[tier] = count

    # Revenue stats for dynamic dashboard
    revenue_pipeline = [
        {"$match": {"status": "completed"}},
        {"$group": {"_id": None, "total": {"$sum": "$amount"}}}
    ]
    revenue_result = await db.payments.aggregate(revenue_pipeline).to_list(1)
    total_revenue = float(revenue_result[0]["total"]) if revenue_result else 0.0

    pipeline_mrr = [
        {"$match": {"membership_plan.is_active": True}},
        {"$project": {
            "monthly_value": {
                "$cond": {
                    "if": {"$eq": ["$membership_plan.duration", "yearly"]},
                    "then": {"$divide": ["$membership_plan.amount", 12]},
                    "else": "$membership_plan.amount"
                }
            }
        }},
        {"$group": {"_id": None, "total": {"$sum": "$monthly_value"}}}
    ]
    mrr_result = await db.users.aggregate(pipeline_mrr).to_list(1)
    mrr = float(mrr_result[0]["total"]) if mrr_result else 0.0

    # Engagement insights
    occupancy_rate = (today_attendance / total_members * 100) if total_members > 0 else 0
    churn_rate = (await db.users.count_documents({"role": "member", "membership_plan.is_active": {"$ne": True}}) / total_members * 100) if total_members > 0 else 0
    # We now rely on the persistent 'notifications' collection for activity tracking
    return AdminDashboardResponse(
        total_members=total_members,
        total_trainers=total_trainers,
        today_attendance=today_attendance,
        active_memberships=active_memberships,
        total_revenue=round(total_revenue, 2),
        monthly_recurring_revenue=round(mrr, 2),
        occupancy_rate=round(occupancy_rate, 2),
        churn_rate=round(churn_rate, 2),
        membership_stats=membership_stats,
        recent_activities=[]
    )

@router.get("/admin/recent-activity")
async def get_admin_recent_activity(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Get complete recent activities for admin with pagination support for 'View All'"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    skip = (page - 1) * page_size
    recent_attendance = await db.attendance.find().sort("timestamp", -1).skip(skip).limit(page_size).to_list(length=page_size)
    total = await db.attendance.count_documents({})

    activities = []
    for attendance in recent_attendance:
        member = await db.users.find_one({"_id": attendance["member_id"]})
        activities.append({
            "type": "attendance",
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "timestamp": attendance["timestamp"]
        })

    return {
        "activities": activities,
        "total": total,
        "page": page,
        "page_size": page_size
    }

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

        streak = await calculate_workout_streak(db, member_id)

        recent_workouts = member_workouts[:10]
        member_progress.append({
            "member_id": str(member_id),
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "completed_workouts": completed,
            "current_streak": streak,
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

    today = datetime.now(timezone.utc).date()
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
        # Fetch from member_workouts for consistency with other dashboard endpoints
        member_workouts = await db.member_workouts.find({"member_id": member_id}).sort("target_date", -1).to_list(length=None)

        total_workouts = len(member_workouts)
        completed = len([w for w in member_workouts if w.get("status") == "completed"])
        pending = len([w for w in member_workouts if w.get("status") in ["assigned", "in_progress"]])

        total_assigned_workouts += total_workouts
        completed_workouts += completed
        pending_workouts += pending

        member = await db.users.find_one({"_id": member_id})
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

        streak = await calculate_workout_streak(db, member_id)

        recent_workouts = member_workouts[:10]
        member_progress.append({
            "member_id": str(member_id),
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "completed_workouts": completed,
            "current_streak": streak,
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

    today = datetime.now(timezone.utc).date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    today_scheduled_workouts = await db.exercise_progress.count_documents({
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
        if valid_till and datetime.now(timezone.utc).replace(tzinfo=None) <= valid_till:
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
                "email": trainer.get("email"),
                "phone_number": trainer.get("phone_number"),
            }

    workout_streak = await calculate_workout_streak(db, member_object_id)

    return MemberDashboardResponse(
        member_name=member.get("name", "Member"),
        total_workouts=total_workouts,
        completed_workouts=completed_workouts,
        pending_workouts=pending_workouts,
        current_streak=workout_streak,
        total_attendance=attendance_count,
        membership_status=membership_status,
        membership_plan=membership_plan,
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
        "created_at": datetime.now(timezone.utc).replace(tzinfo=None),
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
