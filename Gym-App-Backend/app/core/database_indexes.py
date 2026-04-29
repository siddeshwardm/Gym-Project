"""Database indexes for performance optimization"""
from motor.motor_asyncio import AsyncIOMotorDatabase


async def create_indexes(db: AsyncIOMotorDatabase):
    """
    Create all necessary database indexes for optimal query performance.
    This should be run on application startup.

    Indexes improve query performance significantly and are essential for production.
    """

    print("Creating database indexes...")

    try:
        # ==================== USERS COLLECTION ====================
        # Email is frequently queried for login
        await db.users.create_index("email", unique=True)

        # Role-based queries (filtering by admin/trainer/member)
        await db.users.create_index("role")

        # Trainer-member relationship queries
        await db.users.create_index("assigned_trainer")

        # Compound index for active users by role
        await db.users.create_index([("role", 1), ("is_active", 1)])

# ==================== WORKOUT CATEGORIES ====================\n        # Name searches\n        await db.workout_categories.create_index("name")\n\n        # Find categories created by specific admin\n        await db.workout_categories.create_index("created_by")\n\n        # Sort by creation date\n        await db.workout_categories.create_index("created_at")\n\n        # Text search index for exercises (search name + description)\n        await db.workout_categories.create_index([\n            ("subtypes.exercises.name", "text"), \n            ("subtypes.exercises.description", "text")\n        ])\n\n        # Muscle groups and equipment indexes\n        await db.workout_categories.create_index("subtypes.exercises.muscle_groups")\n        await db.workout_categories.create_index("subtypes.exercises.equipment")


        # ==================== EXERCISE PROGRESS ====================
        # Find progress by member
        await db.exercise_progress.create_index("member_id")

        # Find progress by routine
        await db.exercise_progress.create_index("routine_id")

        # Find progress by exercise
        await db.exercise_progress.create_index("exercise_id")

        # Compound index for member's progress sorted by date (most common query)
        await db.exercise_progress.create_index([("member_id", 1), ("timestamp", -1)])

        # Compound index for routine progress sorted by date
        await db.exercise_progress.create_index([("routine_id", 1), ("timestamp", -1)])

        # Compound index for exercise progress over time
        await db.exercise_progress.create_index([("exercise_id", 1), ("timestamp", -1)])

        # Filter by status
        await db.exercise_progress.create_index("status")

        # ==================== OLD WORKOUTS (BACKWARD COMPATIBILITY) ====================
        # Find workouts by creator
        await db.workouts.create_index("created_by")

        # Sort by creation date
        await db.workouts.create_index("created_at")

        # Search by name
        await db.workouts.create_index("name")



        # ==================== ATTENDANCE ====================
        # Find attendance by member
        await db.attendance.create_index("member_id")

        # Compound index for member attendance by date
        await db.attendance.create_index([("member_id", 1), ("timestamp", -1)])

        # Find today's attendance (sorted by time)
        await db.attendance.create_index("timestamp")

        # ==================== QR CODES ====================
        # Find active QR code
        await db.qr_codes.create_index("is_active")

        # Find QR code by token
        await db.qr_codes.create_index("qr_token", unique=True)

        # ==================== DAILY WEIGHT LOGS ====================
        # One entry per member per day (UTC date string)
        await db.weight_logs.create_index([("member_id", 1), ("date", 1)], unique=True)
        await db.weight_logs.create_index([("member_id", 1), ("date", -1)])

        print("All database indexes created successfully.")
        print("  - Users: 4 indexes")
        print("  - Workout Categories: 3 indexes")
        print("  - Exercise Progress: 7 indexes")
        print("  - Workouts: 3 indexes")
        print("  - Attendance: 3 indexes")
        print("  - QR Codes: 2 indexes")
        print("  - Weight Logs: 2 indexes")
        print("  Total: 22 indexes for optimal performance")

    except Exception as e:
        print(f"Error creating indexes: {e}")
        # Don't fail startup if indexes fail - they might already exist
        print("Continuing startup despite index creation error...")


async def drop_all_indexes(db: AsyncIOMotorDatabase):
    """
    Drop all indexes (except _id). Use this only if you need to recreate indexes.
    WARNING: This will impact performance until indexes are recreated.
    """
    collections = [
        "users", "workout_categories", "exercise_progress",
        "workouts", "attendance", "qr_codes"
    ]

    for collection_name in collections:
        try:
            await db[collection_name].drop_indexes()
            print(f"Dropped indexes from {collection_name}")
        except Exception as e:
            print(f"Error dropping indexes from {collection_name}: {e}")
