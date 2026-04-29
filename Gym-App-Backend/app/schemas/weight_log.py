from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


WeightUnit = Literal["kg", "lb"]


class DailyWeightCreate(BaseModel):
    weight: float = Field(gt=0)
    unit: WeightUnit = "kg"


class DailyWeightStatusResponse(BaseModel):
    date: str  # YYYY-MM-DD (UTC)
    logged: bool
    weight: Optional[float] = None
    unit: Optional[WeightUnit] = None


class DailyWeightResponse(BaseModel):
    id: str
    member_id: str
    date: str  # YYYY-MM-DD (UTC)
    weight: float
    unit: WeightUnit
    created_at: datetime
    updated_at: datetime

