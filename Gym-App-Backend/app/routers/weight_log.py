from __future__ import annotations

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends

from app.core.database import get_database
from app.schemas.weight_log import DailyWeightCreate, DailyWeightResponse, DailyWeightStatusResponse
from app.utils.dependencies import require_role


router = APIRouter(prefix="/weight", tags=["Weight"])


def _today_utc_date() -> str:
    return datetime.now(timezone.utc).date().isoformat()


@router.get("/daily/status", response_model=DailyWeightStatusResponse)
async def daily_weight_status(
    current_user=Depends(require_role("member")),
    db=Depends(get_database),
):
    today = _today_utc_date()
    existing = await db.weight_logs.find_one(
        {"member_id": ObjectId(str(current_user.id)), "date": today},
        projection={"weight": 1, "unit": 1, "date": 1},
    )
    if not existing:
        return DailyWeightStatusResponse(date=today, logged=False)

    return DailyWeightStatusResponse(
        date=existing["date"],
        logged=True,
        weight=existing.get("weight"),
        unit=existing.get("unit"),
    )


@router.post("/daily", response_model=DailyWeightResponse)
async def upsert_daily_weight(
    payload: DailyWeightCreate,
    current_user=Depends(require_role("member")),
    db=Depends(get_database),
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    today = _today_utc_date()
    member_id = ObjectId(str(current_user.id))

    await db.weight_logs.update_one(
        {"member_id": member_id, "date": today},
        {
            "$set": {"weight": payload.weight, "unit": payload.unit, "updated_at": now},
            "$setOnInsert": {"created_at": now},
        },
        upsert=True,
    )

    saved = await db.weight_logs.find_one({"member_id": member_id, "date": today})
    return DailyWeightResponse(
        id=str(saved["_id"]),
        member_id=str(saved["member_id"]),
        date=saved["date"],
        weight=saved["weight"],
        unit=saved.get("unit", "kg"),
        created_at=saved["created_at"],
        updated_at=saved["updated_at"],
    )
