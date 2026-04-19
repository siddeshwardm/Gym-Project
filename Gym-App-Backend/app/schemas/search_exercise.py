from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class SearchExerciseResponse(BaseModel):
    id: str
    category_id: str
    category_name: str
    subtype_id: str
    subtype_name: str
    name: str
    description: Optional[str] = None
    default_sets: int
    default_reps: int
    media_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    muscle_groups: List[str] = []
    equipment: List[str] = []


class SearchResponse(BaseModel):
    exercises: List[SearchExerciseResponse]
    total: int

