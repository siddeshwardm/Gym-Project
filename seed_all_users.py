import asyncio
from motor import motor_asyncio
from bson import ObjectId
from datetime import datetime
import hashlib
import bcrypt

async def seed_all_users_and_data():
    """Seed complete gym data with trainer, admin, and member accounts"""
    client = motor_asyncio.AsyncIOMotorClient("mongodb+srv://varahifarmscom:2gSCA36w6jeAA5um@cluster0.gkfxcq3.mongodb.net/?retryWrites=true&w=majority&ssl=true&tlsAllowInvalidCertificates=false")
    db = client.gym_management
    
    print("🔄 Clearing existing data...")
    
    # Function to hash password correctly (matching backend security.py)
    def get_password_hash(password: str) -> str:
        password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        password_bytes = password_hash.encode('utf-8')[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    # Clear existing data
    await db.users.delete_many({})
    await db.workout_categories.delete_many({})
    
    admin_id = ObjectId()
    trainer_id = ObjectId()
    member_ids = [ObjectId() for _ in range(3)]
    
    # Hash the password correctly
    correct_password_hash = get_password_hash("password123")
    
    print("👤 Creating users...")
    
    # Create admin
    admin = {
        "_id": admin_id,
        "email": "admin@gym.com",
        "name": "Admin User",
        "password_hash": correct_password_hash,
        "phone_number": "+0000000000",
        "role": "admin",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    
    # Create trainer
    trainer = {
        "_id": trainer_id,
        "email": "trainer1@gym.com",
        "name": "Trainer One",
        "password_hash": correct_password_hash,
        "phone_number": "+1234567890",
        "role": "trainer",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    
    # Create members
    members = [
        {
            "_id": member_ids[0],
            "email": "member1@gym.com",
            "name": "Siddesh",
            "password_hash": correct_password_hash,
            "phone_number": "+1111111111",
            "role": "member",
            "assigned_trainer": trainer_id,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "_id": member_ids[1],
            "email": "member2@gym.com",
            "name": "Member Two",
            "password_hash": correct_password_hash,
            "phone_number": "+2222222222",
            "role": "member",
            "assigned_trainer": trainer_id,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "_id": member_ids[2],
            "email": "member3@gym.com",
            "name": "Member Three",
            "password_hash": correct_password_hash,
            "phone_number": "+3333333333",
            "role": "member",
            "assigned_trainer": trainer_id,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
    ]
    
    await db.users.insert_one(admin)
    await db.users.insert_one(trainer)
    await db.users.insert_many(members)
    
    print("🏋️  Creating workout categories...")
    
    # Create workout categories with subtypes
    categories = [
        {
            "_id": ObjectId(),
            "name": "Chest",
            "description": "Chest muscle group exercises",
            "created_by": trainer_id,
            "created_at": datetime.utcnow(),
            "subtypes": [
                {
                    "_id": ObjectId(),
                    "name": "Chest - Cardio Running",
                    "created_at": datetime.utcnow(),
                    "exercises": [
                        {
                            "_id": ObjectId(),
                            "name": "Treadmill Running",
                            "description": "Run on treadmill",
                            "default_sets": 1,
                            "default_reps": 30,
                            "created_at": datetime.utcnow(),
                        },
                        {
                            "_id": ObjectId(),
                            "name": "Incline Walking",
                            "description": "Walk on incline",
                            "default_sets": 1,
                            "default_reps": 20,
                            "created_at": datetime.utcnow(),
                        }
                    ]
                },
                {
                    "_id": ObjectId(),
                    "name": "Bench Press",
                    "created_at": datetime.utcnow(),
                    "exercises": [
                        {
                            "_id": ObjectId(),
                            "name": "Barbell Bench Press",
                            "description": "Bench press with barbell",
                            "default_sets": 3,
                            "default_reps": 8,
                            "created_at": datetime.utcnow(),
                        },
                        {
                            "_id": ObjectId(),
                            "name": "Dumbbell Bench Press",
                            "description": "Bench press with dumbbells",
                            "default_sets": 3,
                            "default_reps": 10,
                            "created_at": datetime.utcnow(),
                        }
                    ]
                }
            ]
        },
        {
            "_id": ObjectId(),
            "name": "Back",
            "description": "Back muscle group exercises",
            "created_by": trainer_id,
            "created_at": datetime.utcnow(),
            "subtypes": [
                {
                    "_id": ObjectId(),
                    "name": "Pull-ups",
                    "created_at": datetime.utcnow(),
                    "exercises": [
                        {
                            "_id": ObjectId(),
                            "name": "Wide Grip Pull-ups",
                            "description": "Pull-ups with wide grip",
                            "default_sets": 3,
                            "default_reps": 8,
                            "created_at": datetime.utcnow(),
                        },
                        {
                            "_id": ObjectId(),
                            "name": "Close Grip Pull-ups",
                            "description": "Pull-ups with close grip",
                            "default_sets": 3,
                            "default_reps": 10,
                            "created_at": datetime.utcnow(),
                        }
                    ]
                },
                {
                    "_id": ObjectId(),
                    "name": "Rowing",
                    "created_at": datetime.utcnow(),
                    "exercises": [
                        {
                            "_id": ObjectId(),
                            "name": "Barbell Row",
                            "description": "Heavy barbell rowing",
                            "default_sets": 3,
                            "default_reps": 8,
                            "created_at": datetime.utcnow(),
                        }
                    ]
                }
            ]
        },
        {
            "_id": ObjectId(),
            "name": "Legs",
            "description": "Leg muscle group exercises",
            "created_by": trainer_id,
            "created_at": datetime.utcnow(),
            "subtypes": [
                {
                    "_id": ObjectId(),
                    "name": "Squats",
                    "created_at": datetime.utcnow(),
                    "exercises": [
                        {
                            "_id": ObjectId(),
                            "name": "Barbell Squats",
                            "description": "Heavy barbell squats",
                            "default_sets": 4,
                            "default_reps": 6,
                            "created_at": datetime.utcnow(),
                        },
                        {
                            "_id": ObjectId(),
                            "name": "Goblet Squats",
                            "description": "Squats holding a kettlebell",
                            "default_sets": 3,
                            "default_reps": 12,
                            "created_at": datetime.utcnow(),
                        }
                    ]
                },
                {
                    "_id": ObjectId(),
                    "name": "Deadlifts",
                    "created_at": datetime.utcnow(),
                    "exercises": [
                        {
                            "_id": ObjectId(),
                            "name": "Conventional Deadlift",
                            "description": "Standard deadlift",
                            "default_sets": 3,
                            "default_reps": 5,
                            "created_at": datetime.utcnow(),
                        }
                    ]
                }
            ]
        }
    ]
    
    await db.workout_categories.insert_many(categories)
    
    print("\n✅ Data seeded successfully!\n")
    print("=" * 50)
    print("🔐 LOGIN CREDENTIALS")
    print("=" * 50)
    
    print("\n👨‍💼 ADMIN LOGIN")
    print("  Email: admin@gym.com")
    print("  Password: password123")
    
    print("\n👨‍🏫 TRAINER LOGIN")
    print("  Email: trainer1@gym.com")
    print("  Password: password123")
    
    print("\n👤 MEMBER ACCOUNTS")
    print("  1. Siddesh (member1@gym.com)")
    print("  2. Member Two (member2@gym.com)")
    print("  3. Member Three (member3@gym.com)")
    print("  All use password: password123")
    
    print("\n" + "=" * 50)
    print("📚 AVAILABLE WORKOUTS")
    print("=" * 50)
    print("\n🏋️ Chest Category")
    print("  • Chest - Cardio Running (2 exercises)")
    print("  • Bench Press (2 exercises)")
    print("\n🏋️ Back Category")
    print("  • Pull-ups (2 exercises)")
    print("  • Rowing (1 exercise)")
    print("\n🏋️ Legs Category")
    print("  • Squats (2 exercises)")
    print("  • Deadlifts (1 exercise)")
    
    print("\n✨ All set! You can now log in.\n")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_all_users_and_data())
