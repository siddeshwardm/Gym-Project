from fastapi import APIRouter, Depends, HTTPException, Query
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database
from app.schemas.booking_schema import (
    BookingCreateRequest, BookingResponse, MyBookingsResponse
)
from app.models import User
from app.utils.dependencies import require_role


router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


# ==================== BOOK CLASS ====================

@router.post("/", response_model=BookingResponse)
async def book_class(
    request: BookingCreateRequest,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    class_obj = await db.classes.find_one({"_id": ObjectId(request.class_id)})

    if not class_obj:
        raise HTTPException(status_code=404, detail="Class not found")

    if len(class_obj.get("booked_members", [])) >= class_obj["capacity"]:
        raise HTTPException(status_code=400, detail="Class full")

    await db.classes.update_one(
        {"_id": ObjectId(request.class_id)},
        {"$addToSet": {"booked_members": ObjectId(str(current_user.id))}}
    )

    booking = {
        "class_id": ObjectId(request.class_id),
        "member_id": ObjectId(str(current_user.id)),
        "booking_status": "confirmed",
        "booked_at": datetime.now(timezone.utc).replace(tzinfo=None)
    }

    result = await db.bookings.insert_one(booking)

    return BookingResponse(
        booking_id=str(result.inserted_id),
        class_id=request.class_id,
        member_id=str(current_user.id),
        booking_status="confirmed",
        booked_at=booking["booked_at"]
    )


# ==================== MY BOOKINGS ====================

@router.get("/my", response_model=MyBookingsResponse)
async def my_bookings(
    status: str | None = Query(None),
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database)
):
    query: dict = {"member_id": ObjectId(str(current_user.id))}
    if status:
        query["booking_status"] = status

    bookings = await db.bookings.find(query).sort("booked_at", -1).to_list(100)

    response = [
        BookingResponse(
            booking_id=str(b["_id"]),
            class_id=str(b["class_id"]),
            member_id=str(b["member_id"]),
            booking_status=b["booking_status"],
            booked_at=b["booked_at"],
            cancelled_at=b.get("cancelled_at"),
        )
        for b in bookings
    ]

    return MyBookingsResponse(bookings=response, total=len(response))


@router.delete("/{booking_id}")
async def cancel_booking(
    booking_id: str,
    current_user: User = Depends(require_role("member")),
    db=Depends(get_database),
):
    booking_oid = ObjectId(booking_id) if ObjectId.is_valid(booking_id) else None
    if not booking_oid:
        raise HTTPException(status_code=400, detail="Invalid booking_id")

    booking = await db.bookings.find_one({"_id": booking_oid, "member_id": ObjectId(str(current_user.id))})
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.get("booking_status") == "cancelled":
        return {"message": "Booking already cancelled"}

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.bookings.update_one({"_id": booking_oid}, {"$set": {"booking_status": "cancelled", "cancelled_at": now}})

    # Remove from class booked list (best-effort).
    try:
        await db.classes.update_one(
            {"_id": booking["class_id"]},
            {"$pull": {"booked_members": ObjectId(str(current_user.id))}},
        )
    except Exception:
        pass

    return {"message": "Booking cancelled"}
