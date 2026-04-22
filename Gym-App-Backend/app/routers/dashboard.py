from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from datetime import datetime, date
from typing import List, Dict, Any
from app.core.database import get_database
from app.schemas import AdminDashboardResponse, TrainerDashboardResponse, MemberDashboardResponse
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
    for membership_type in ["monthly", "quarterly", "half-yearly", "yearly"]:
        count = await db.users.count_documents({
            "role": "member",
            "membership_plan.type": membership_type,
            "membership_plan.is_active": True
        })
        membership_stats[membership_type] = count

    recent_activities = []
    recent_attendance = await db.attendance.find().sort("timestamp", -1).limit(5).to_list(length=5)
    for attendance in recent_attendance:
        member = await db.users.find_one({"_id": attendance["member_id"]})
        recent_activities.append({
            "type": "attendance",
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "timestamp": attendance["timestamp"]
        })

    return AdminDashboardResponse(
        total_members=total_members,
        total_trainers=total_trainers,
        today_attendance=today_attendance,
        active_memberships=active_memberships,
        membership_stats=membership_stats,
        recent_activities=recent_activities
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

    for member_id in member_ids:
        progress_logs = await db.exercise_progress.find({
            "member_id": member_id
        }).sort("timestamp", -1).limit(10).to_list(length=10)

        completed_workouts = await db.exercise_progress.count_documents({
            "member_id": member_id,
            "status": "completed"
        })

        member = await db.users.find_one({"_id": member_id})
        member_progress.append({
            "member_id": str(member_id),
            "member_name": member.get("name", "Unknown") if member else "Unknown",
            "completed_workouts": completed_workouts,
            "recent_progress": [
                {
                    "workout_id": str(log["workout_id"]),
                    "status": log["status"],
                    "timestamp": log["timestamp"]
                }
                for log in progress_logs
            ]
        })

    return TrainerDashboardResponse(
        assigned_members=assigned_members_data,
        member_progress=member_progress
    )


@router.get("/member/{member_id}", response_model=MemberDashboardResponse)
async def get_member_dashboard(
    member_id: str,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    if current_user.role == "member" and str(current_user.id) != member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only view your own dashboard"
        )

    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": ObjectId(member_id)})
        if not member or member.get("assigned_trainer") != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only view dashboard of assigned members"
            )

    member = await db.users.find_one({"_id": ObjectId(member_id)})
    if not member or member["role"] != "member":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )


    total_completed = await db.exercise_progress.count_documents({
        "member_id": ObjectId(member_id),
        "status": "completed"
    })

    progress_summary = {
        "total_completed_workouts": total_completed
    }

    attendance_count = await db.attendance.count_documents({
        "member_id": ObjectId(member_id)
    })

    membership_plan = member.get("membership_plan")
    membership_status = {
        "plan": membership_plan,
        "is_active": False,
        "days_remaining": 0
    }

    if membership_plan:
        valid_till = membership_plan.get("valid_till")
        if valid_till and datetime.utcnow() <= valid_till:
            membership_status["is_active"] = True
            days_remaining = (valid_till - datetime.utcnow()).days
            membership_status["days_remaining"] = max(0, days_remaining)

    return MemberDashboardResponse(
        progress_summary=progress_summary,
        attendance_count=attendance_count,
        membership_status=membership_status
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