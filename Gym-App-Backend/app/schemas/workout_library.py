from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


# Exercise Schemas
class ExerciseCreate(BaseModel):
    name: str
    description: Optional[str] = None
    default_sets: int = 2
    default_reps: int = 20
    media_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    muscle_groups: List[str] = []
    equipment: List[str] = []


class ExerciseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    default_sets: Optional[int] = None
    default_reps: Optional[int] = None
    media_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    muscle_groups: Optional[List[str]] = None
    equipment: Optional[List[str]] = None


class ExerciseResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    default_sets: int
    default_reps: int
    media_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    muscle_groups: List[str] = []
    equipment: List[str] = []
    created_at: datetime


# Subtype Schemas
class SubtypeCreate(BaseModel):
    name: str


class SubtypeUpdate(BaseModel):
    name: Optional[str] = None


class SubtypeResponse(BaseModel):
    id: str
    name: str
    exercises: List[ExerciseResponse] = []
    created_at: datetime


# Category Schemas
class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class CategoryResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    subtypes: List[SubtypeResponse] = []
    created_by: str
    created_at: datetime


class CategoryListResponse(BaseModel):
    categories: List[CategoryResponse]
    total: int

