from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from bson import ObjectId
from typing import List, Optional
from datetime import datetime
from app.core.database import get_database
from app.schemas.workout_library import (
    CategoryCreate, CategoryUpdate, CategoryResponse, CategoryListResponse,
    SubtypeCreate, SubtypeUpdate, SubtypeResponse,
    ExerciseCreate, ExerciseUpdate, ExerciseResponse
)
from app.schemas.search_exercise import SearchResponse
from app.models import User
from app.utils.dependencies import require_role, require_roles
from app.core.cloudinary_service import upload_media
from bson import Regex


router = APIRouter(prefix="/workout-library", tags=["Workout Library"])


# ==================== CATEGORY ENDPOINTS ====================

@router.post("/category", response_model=CategoryResponse)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin creates a new workout category"""
    category_dict = {
        "name": category_data.name,
        "description": category_data.description,
        "subtypes": [],
        "created_by": ObjectId(str(current_user.id)),
        "created_at": datetime.utcnow()
    }

    result = await db.workout_categories.insert_one(category_dict)
    created_category = await db.workout_categories.find_one({"_id": result.inserted_id})

    return CategoryResponse(
        id=str(created_category["_id"]),
        name=created_category["name"],
        description=created_category.get("description"),
        subtypes=[],
        created_by=str(created_category["created_by"]),
        created_at=created_category["created_at"]
    )


@router.get("/categories", response_model=CategoryListResponse)
async def get_categories(
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get all workout categories with subtypes and exercises"""
    categories = await db.workout_categories.find().sort("created_at", -1).to_list(length=None)

    category_list = []
    for category in categories:
        subtypes_response = []
        for subtype in category.get("subtypes", []):
            exercises_response = [
                ExerciseResponse(
                    id=str(exercise["_id"]),
                    name=exercise["name"],
                    description=exercise.get("description"),
                    default_sets=exercise.get("default_sets", 2),
                    default_reps=exercise.get("default_reps", 20),
                    media_url=exercise.get("media_url"),
                    thumbnail_url=exercise.get("thumbnail_url"),
                    muscle_groups=exercise.get("muscle_groups", []),
                    equipment=exercise.get("equipment", []),
                    created_at=exercise.get("created_at", datetime.utcnow())
                )
                for exercise in subtype.get("exercises", [])
            ]

            subtypes_response.append(SubtypeResponse(
                id=str(subtype["_id"]),
                name=subtype["name"],
                exercises=exercises_response,
                created_at=subtype.get("created_at", datetime.utcnow())
            ))

        category_list.append(CategoryResponse(
            id=str(category["_id"]),
            name=category["name"],
            description=category.get("description"),
            subtypes=subtypes_response,
            created_by=str(category["created_by"]),
            created_at=category["created_at"]
        ))

    return CategoryListResponse(
        categories=category_list,
        total=len(category_list)
    )


@router.get("/category/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: str,
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Get a specific category with all subtypes and exercises"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    subtypes_response = []
    for subtype in category.get("subtypes", []):
        exercises_response = [
            ExerciseResponse(
                id=str(exercise["_id"]),
                name=exercise["name"],
                description=exercise.get("description"),
                default_sets=exercise.get("default_sets", 2),
                default_reps=exercise.get("default_reps", 20),
                media_url=exercise.get("media_url"),
                thumbnail_url=exercise.get("thumbnail_url"),
                muscle_groups=exercise.get("muscle_groups", []),
                equipment=exercise.get("equipment", []),
                created_at=exercise.get("created_at", datetime.utcnow())
            )
            for exercise in subtype.get("exercises", [])
        ]

        subtypes_response.append(SubtypeResponse(
            id=str(subtype["_id"]),
            name=subtype["name"],
            exercises=exercises_response,
            created_at=subtype.get("created_at", datetime.utcnow())
        ))

    return CategoryResponse(
        id=str(category["_id"]),
        name=category["name"],
        description=category.get("description"),
        subtypes=subtypes_response,
        created_by=str(category["created_by"]),
        created_at=category["created_at"]
    )


@router.put("/category/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: str,
    category_update: CategoryUpdate,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin updates a category"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    update_data = {}
    if category_update.name is not None:
        update_data["name"] = category_update.name
    if category_update.description is not None:
        update_data["description"] = category_update.description

    if update_data:
        await db.workout_categories.update_one(
            {"_id": ObjectId(category_id)},
            {"$set": update_data}
        )

    updated_category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})

    subtypes_response = []
    for subtype in updated_category.get("subtypes", []):
        exercises_response = [
            ExerciseResponse(
                id=str(exercise["_id"]),
                name=exercise["name"],
                description=exercise.get("description"),
                default_sets=exercise.get("default_sets", 2),
                default_reps=exercise.get("default_reps", 20),
                media_url=exercise.get("media_url"),
                thumbnail_url=exercise.get("thumbnail_url"),
                muscle_groups=exercise.get("muscle_groups", []),
                equipment=exercise.get("equipment", []),
                created_at=exercise.get("created_at", datetime.utcnow())
            )
            for exercise in subtype.get("exercises", [])
        ]

        subtypes_response.append(SubtypeResponse(
            id=str(subtype["_id"]),
            name=subtype["name"],
            exercises=exercises_response,
            created_at=subtype.get("created_at", datetime.utcnow())
        ))

    return CategoryResponse(
        id=str(updated_category["_id"]),
        name=updated_category["name"],
        description=updated_category.get("description"),
        subtypes=subtypes_response,
        created_by=str(updated_category["created_by"]),
        created_at=updated_category["created_at"]
    )


@router.delete("/category/{category_id}")
async def delete_category(
    category_id: str,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin deletes a category"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    await db.workout_categories.delete_one({"_id": ObjectId(category_id)})
    return {"message": "Category deleted successfully"}


# ==================== SUBTYPE ENDPOINTS ====================

@router.post("/category/{category_id}/subtype", response_model=SubtypeResponse)
async def create_subtype(
    category_id: str,
    subtype_data: SubtypeCreate,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin creates a subtype under a category"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    subtype_dict = {
        "_id": ObjectId(),
        "name": subtype_data.name,
        "exercises": [],
        "created_at": datetime.utcnow()
    }

    await db.workout_categories.update_one(
        {"_id": ObjectId(category_id)},
        {"$push": {"subtypes": subtype_dict}}
    )

    return SubtypeResponse(
        id=str(subtype_dict["_id"]),
        name=subtype_dict["name"],
        exercises=[],
        created_at=subtype_dict["created_at"]
    )


@router.put("/category/{category_id}/subtype/{subtype_id}", response_model=SubtypeResponse)
async def update_subtype(
    category_id: str,
    subtype_id: str,
    subtype_update: SubtypeUpdate,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin updates a subtype"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    subtype_found = False
    for subtype in category.get("subtypes", []):
        if str(subtype["_id"]) == subtype_id:
            subtype_found = True
            break

    if not subtype_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subtype not found"
        )

    if subtype_update.name is not None:
        await db.workout_categories.update_one(
            {"_id": ObjectId(category_id), "subtypes._id": ObjectId(subtype_id)},
            {"$set": {"subtypes.$.name": subtype_update.name}}
        )

    updated_category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})

    updated_subtype = None
    for subtype in updated_category.get("subtypes", []):
        if str(subtype["_id"]) == subtype_id:
            updated_subtype = subtype
            break

    exercises_response = [
        ExerciseResponse(
            id=str(exercise["_id"]),
            name=exercise["name"],
            description=exercise.get("description"),
            default_sets=exercise.get("default_sets", 2),
            default_reps=exercise.get("default_reps", 20),
            media_url=exercise.get("media_url"),
            thumbnail_url=exercise.get("thumbnail_url"),
            muscle_groups=exercise.get("muscle_groups", []),
            equipment=exercise.get("equipment", []),
            created_at=exercise.get("created_at", datetime.utcnow())
        )
        for exercise in updated_subtype.get("exercises", [])
    ]

    return SubtypeResponse(
        id=str(updated_subtype["_id"]),
        name=updated_subtype["name"],
        exercises=exercises_response,
        created_at=updated_subtype.get("created_at", datetime.utcnow())
    )


@router.delete("/category/{category_id}/subtype/{subtype_id}")
async def delete_subtype(
    category_id: str,
    subtype_id: str,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin deletes a subtype"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    await db.workout_categories.update_one(
        {"_id": ObjectId(category_id)},
        {"$pull": {"subtypes": {"_id": ObjectId(subtype_id)}}}
    )

    return {"message": "Subtype deleted successfully"}


# ==================== EXERCISE ENDPOINTS ====================

@router.post("/category/{category_id}/subtype/{subtype_id}/exercise", response_model=ExerciseResponse)
async def create_exercise(
    category_id: str,
    subtype_id: str,
    exercise_data: ExerciseCreate,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin creates an exercise under a subtype with new fields support"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    subtype_found = False
    for subtype in category.get("subtypes", []):
        if str(subtype["_id"]) == subtype_id:
            subtype_found = True
            break

    if not subtype_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subtype not found"
        )

    exercise_dict = {
        "_id": ObjectId(),
        "name": exercise_data.name,
        "description": exercise_data.description,
        "default_sets": exercise_data.default_sets,
        "default_reps": exercise_data.default_reps,
        "media_url": exercise_data.media_url,
        "thumbnail_url": exercise_data.thumbnail_url,
        "muscle_groups": exercise_data.muscle_groups,
        "equipment": exercise_data.equipment,
        "created_at": datetime.utcnow()
    }

    await db.workout_categories.update_one(
        {"_id": ObjectId(category_id), "subtypes._id": ObjectId(subtype_id)},
        {"$push": {"subtypes.$.exercises": exercise_dict}}
    )

    return ExerciseResponse(
        id=str(exercise_dict["_id"]),
        name=exercise_dict["name"],
        description=exercise_dict["description"],
        default_sets=exercise_dict["default_sets"],
        default_reps=exercise_dict["default_reps"],
        media_url=exercise_dict["media_url"],
        thumbnail_url=exercise_dict["thumbnail_url"],
        muscle_groups=exercise_dict["muscle_groups"],
        equipment=exercise_dict["equipment"],
        created_at=exercise_dict["created_at"]
    )


@router.put("/category/{category_id}/subtype/{subtype_id}/exercise/{exercise_id}/media", response_model=ExerciseResponse)
async def upload_exercise_media(
    category_id: str,
    subtype_id: str,
    exercise_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin uploads media for an exercise"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    subtype_index = -1
    exercise_index = -1
    for s_idx, subtype in enumerate(category.get("subtypes", [])):
        if str(subtype["_id"]) == subtype_id:
            subtype_index = s_idx
            for e_idx, exercise in enumerate(subtype.get("exercises", [])):
                if str(exercise["_id"]) == exercise_id:
                    exercise_index = e_idx
                    break
            break

    if subtype_index == -1 or exercise_index == -1:
        raise HTTPException(status_code=404, detail="Exercise not found")

    # Upload to Cloudinary
    upload_result = await upload_media(file)
    
    # Update exercise with media URLs
    update_field = f"subtypes.{subtype_index}.exercises.{exercise_index}"
    await db.workout_categories.update_one(
        {"_id": ObjectId(category_id)},
        {
            "$set": {
                f"{update_field}.media_url": upload_result["media_url"],
                f"{update_field}.thumbnail_url": upload_result["thumbnail_url"]
            }
        }
    )

    # Return updated exercise
    updated_category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    updated_exercise = updated_category["subtypes"][subtype_index]["exercises"][exercise_index]

    return ExerciseResponse(
        id=str(updated_exercise["_id"]),
        name=updated_exercise["name"],
        description=updated_exercise.get("description"),
        default_sets=updated_exercise.get("default_sets", 2),
        default_reps=updated_exercise.get("default_reps", 20),
        media_url=updated_exercise.get("media_url"),
        thumbnail_url=updated_exercise.get("thumbnail_url"),
        muscle_groups=updated_exercise.get("muscle_groups", []),
        equipment=updated_exercise.get("equipment", []),
        created_at=updated_exercise.get("created_at", datetime.utcnow())
    )


@router.get("/search", response_model=SearchResponse)
async def search_exercises(
    q: Optional[str] = Query(None, description="Search term for name/description"),
    muscle_group: Optional[str] = Query(None),
    equipment: Optional[str] = Query(None),
    category_id: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    current_user: User = Depends(require_roles(["admin", "trainer", "member"])),
    db=Depends(get_database)
):
    """Search exercises by text, muscle group, equipment"""
    pipeline = []

    # Category filter
    if category_id:
        pipeline.append({"$match": {"_id": ObjectId(category_id)}})

    # Unwind nested structure
    pipeline.extend([
        {"$unwind": "$subtypes"},
        {"$unwind": "$subtypes.exercises"}
    ])

    # Text search fallback to regex on exercise name/description
    if q:
        pipeline.append({
            "$match": {
                "$or": [
                    {"subtypes.exercises.name": {"$regex": q, "$options": "i"}},
                    {"subtypes.exercises.description": {"$regex": q, "$options": "i"}}
                ]
            }
        })

    # Muscle group filter
    if muscle_group:
        pipeline.append({
            "$match": {
                "subtypes.exercises.muscle_groups": muscle_group
            }
        })

    # Equipment filter
    if equipment:
        pipeline.append({
            "$match": {
                "subtypes.exercises.equipment": equipment
            }
        })

    # Project flat structure
    pipeline.append({
        "$project": {
            "id": "$subtypes.exercises._id",
            "category_id": "$_id",
            "category_name": "$name",
            "subtype_id": "$subtypes._id",
            "subtype_name": "$subtypes.name",
            "name": "$subtypes.exercises.name",
            "description": "$subtypes.exercises.description",
            "default_sets": "$subtypes.exercises.default_sets",
            "default_reps": "$subtypes.exercises.default_reps",
            "media_url": "$subtypes.exercises.media_url",
            "thumbnail_url": "$subtypes.exercises.thumbnail_url",
            "muscle_groups": "$subtypes.exercises.muscle_groups",
            "equipment": "$subtypes.exercises.equipment"
        }
    })

    # Sort and limit
    pipeline.extend([
        {"$sort": {"name": 1}},
        {"$limit": limit}
    ])

    results = await db.workout_categories.aggregate(pipeline).to_list(length=None)

    for item in results:
        item["id"] = str(item["id"])
        item["category_id"] = str(item["category_id"])
        item["subtype_id"] = str(item["subtype_id"])

    return SearchResponse(
        exercises=results,
        total=len(results)
    )


@router.put("/category/{category_id}/subtype/{subtype_id}/exercise/{exercise_id}", response_model=ExerciseResponse)
async def update_exercise(
    category_id: str,
    subtype_id: str,
    exercise_id: str,
    exercise_update: ExerciseUpdate,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin updates an exercise"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    # Find subtype and exercise
    subtype_index = -1
    exercise_index = -1
    for s_idx, subtype in enumerate(category.get("subtypes", [])):
        if str(subtype["_id"]) == subtype_id:
            subtype_index = s_idx
            for e_idx, exercise in enumerate(subtype.get("exercises", [])):
                if str(exercise["_id"]) == exercise_id:
                    exercise_index = e_idx
                    break
            break

    if subtype_index == -1 or exercise_index == -1:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subtype or Exercise not found"
        )

    update_fields = {}
    if exercise_update.name is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.name"] = exercise_update.name
    if exercise_update.description is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.description"] = exercise_update.description
    if exercise_update.default_sets is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.default_sets"] = exercise_update.default_sets
    if exercise_update.default_reps is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.default_reps"] = exercise_update.default_reps
    if exercise_update.media_url is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.media_url"] = exercise_update.media_url
    if exercise_update.thumbnail_url is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.thumbnail_url"] = exercise_update.thumbnail_url
    if exercise_update.muscle_groups is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.muscle_groups"] = exercise_update.muscle_groups
    if exercise_update.equipment is not None:
        update_fields[f"subtypes.{subtype_index}.exercises.{exercise_index}.equipment"] = exercise_update.equipment

    if update_fields:
        await db.workout_categories.update_one(
            {"_id": ObjectId(category_id)},
            {"$set": update_fields}
        )

    updated_category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    updated_exercise = updated_category["subtypes"][subtype_index]["exercises"][exercise_index]

    return ExerciseResponse(
        id=str(updated_exercise["_id"]),
        name=updated_exercise["name"],
        description=updated_exercise.get("description"),
        default_sets=updated_exercise.get("default_sets", 2),
        default_reps=updated_exercise.get("default_reps", 20),
        media_url=updated_exercise.get("media_url"),
        thumbnail_url=updated_exercise.get("thumbnail_url"),
        muscle_groups=updated_exercise.get("muscle_groups", []),
        equipment=updated_exercise.get("equipment", []),
        created_at=updated_exercise.get("created_at", datetime.utcnow())
    )


@router.delete("/category/{category_id}/subtype/{subtype_id}/exercise/{exercise_id}")
async def delete_exercise(
    category_id: str,
    subtype_id: str,
    exercise_id: str,
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """Admin deletes an exercise"""
    category = await db.workout_categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    await db.workout_categories.update_one(
        {"_id": ObjectId(category_id), "subtypes._id": ObjectId(subtype_id)},
        {"$pull": {"subtypes.$.exercises": {"_id": ObjectId(exercise_id)}}}
    )

    return {"message": "Exercise deleted successfully"}

