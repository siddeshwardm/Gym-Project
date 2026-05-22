from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime, date, timedelta, timezone
from bson import ObjectId
from typing import List
from app.core.database import get_database
from app.schemas import AttendanceLog, AttendanceResponse, AttendanceListResponse, QRScanRequest, QRScanResponse
from app.models import User, Attendance
from app.utils.dependencies import get_current_user, require_roles
from app.utils.helpers import convert_objectid_to_str
from app.services.qr_code_service import qr_code_service

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.post("/log", response_model=AttendanceResponse)
async def log_attendance(
    attendance_data: AttendanceLog,
    current_user: User = Depends(require_roles(["member"])),
    db=Depends(get_database)
):
    member_id = ObjectId(attendance_data.member_id)

    if str(current_user.id) != attendance_data.member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only log your own attendance"
        )

    today = datetime.now(timezone.utc).date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    existing_attendance = await db.attendance.find_one({
        "member_id": member_id,
        "timestamp": {"$gte": today_start, "$lte": today_end}
    })

    if existing_attendance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Attendance already logged for today"
        )

    attendance_record = {
        "member_id": member_id,
        "timestamp": datetime.now(timezone.utc).replace(tzinfo=None)
    }

    result = await db.attendance.insert_one(attendance_record)
    created_attendance = await db.attendance.find_one({"_id": result.inserted_id})

    return AttendanceResponse(
        id=str(created_attendance["_id"]),
        member_id=str(created_attendance["member_id"]),
        timestamp=created_attendance["timestamp"]
    )


@router.get("/member/{member_id}", response_model=AttendanceListResponse)
async def get_member_attendance(
    member_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    if current_user.role == "member" and str(current_user.id) != member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only view your own attendance"
        )

    if current_user.role == "trainer":
        member = await db.users.find_one({"_id": ObjectId(member_id)})
        if not member or member.get("assigned_trainer") != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only view attendance of assigned members"
            )

    attendance_records = await db.attendance.find(
        {"member_id": ObjectId(member_id)}
    ).sort("timestamp", -1).to_list(length=None)

    attendances = [
        AttendanceResponse(
            id=str(record["_id"]),
            member_id=str(record["member_id"]),
            timestamp=record["timestamp"]
        )
        for record in attendance_records
    ]

    return AttendanceListResponse(
        attendances=attendances,
        total=len(attendances)
    )


@router.get("/today", response_model=AttendanceListResponse)
async def get_today_attendance(
    current_user: User = Depends(require_roles(["admin", "trainer"])),
    db=Depends(get_database)
):
    today = datetime.now(timezone.utc).date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    query = {
        "timestamp": {"$gte": today_start, "$lte": today_end}
    }

    if current_user.role == "trainer":
        assigned_members = await db.users.find(
            {"assigned_trainer": current_user.id}
        ).to_list(length=None)

        member_ids = [member["_id"] for member in assigned_members]
        query["member_id"] = {"$in": member_ids}

    attendance_records = await db.attendance.find(query).sort("timestamp", -1).to_list(length=None)

    attendances = [
        AttendanceResponse(
            id=str(record["_id"]),
            member_id=str(record["member_id"]),
            timestamp=record["timestamp"]
        )
        for record in attendance_records
    ]

    return AttendanceListResponse(
        attendances=attendances,
        total=len(attendances)
    )


@router.post("/scan-qr", response_model=QRScanResponse)
async def scan_qr_attendance(
    qr_data: QRScanRequest,
    current_user: User = Depends(require_roles(["member", "trainer"])),
    db=Depends(get_database)
):
    """
    Member scans QR code to log attendance
    QR code must match the current active QR code in the system
    """
    # Clean the token and search in both possible fields (token and raw data)
    token = qr_data.qr_token.strip()
    qr_record = await db.qr_codes.find_one({
        "$or": [
            {"qr_token": token},
            {"qr_code_data": token}
        ]
    })

    if not qr_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="QR code not recognized. You might be using an old file or the system has generated a new one. Please use the latest download."
        )

    # Enforce 5-minute validity window
    now = datetime.now(timezone.utc)
    created_at = qr_record["created_at"]
    
    # Ensure created_at is timezone-aware for comparison
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    # Check if the code is older than 5 minutes
    if (now - created_at) > timedelta(minutes=5):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This QR code has expired (it is only valid for 5 minutes). Please generate a new one."
        )

    # Check if already logged attendance today
    today = datetime.now(timezone.utc).date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    existing_attendance = await db.attendance.find_one({
        "member_id": current_user.id,
        "timestamp": {"$gte": today_start, "$lte": today_end}
    })

    if existing_attendance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Attendance already logged for today"
        )

    # Create attendance record
    attendance_record = {
        "member_id": current_user.id,
        "timestamp": datetime.now(timezone.utc).replace(tzinfo=None),
        "check_in_method": "qr_code"
    }

    result = await db.attendance.insert_one(attendance_record)
    created_attendance = await db.attendance.find_one({"_id": result.inserted_id})

    return QRScanResponse(
        message="Attendance logged successfully via QR code",
        attendance_id=str(created_attendance["_id"]),
        member_id=str(created_attendance["member_id"]),
        timestamp=created_attendance["timestamp"]
    )