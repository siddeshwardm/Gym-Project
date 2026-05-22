import asyncio
from datetime import datetime
import hashlib

import bcrypt
from bson import ObjectId
from motor import motor_asyncio


async def seed_data():
    """
    Local dev seeding script.

    Must match backend defaults in `Gym-App-Backend/app/core/config.py`:
    - MongoDB URL: mongodb://localhost:27017
    - Database name: gym_management

    Seeded credentials:
    - admin@gym.com / password123
    - trainer1@gym.com / password123
    - member1@gym.com / password123 (and member2/member3)
    """

    client = motor_asyncio.AsyncIOMotorClient("mongodb://localhost:27017")
    db = client.gym_management

    def get_password_hash(password: str) -> str:
        # Match backend `app/core/security.py` (bcrypt(sha256(password))).
        password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        password_bytes = password_hash.encode("utf-8")[:72]
        return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")

    # Clear existing data
    await db.users.delete_many({})

    password_hash = get_password_hash("password123")

    admin_id = ObjectId()
    trainer_id = ObjectId()
    member_ids = [ObjectId() for _ in range(3)]

    admin = {
        "_id": admin_id,
        "email": "admin@gym.com",
        "name": "Admin User",
        "password_hash": password_hash,
        "phone_number": "+0000000000",
        "role": "admin",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    trainer = {
        "_id": trainer_id,
        "email": "trainer1@gym.com",
        "name": "Trainer One",
        "password_hash": password_hash,
        "phone_number": "+1234567890",
        "role": "trainer",
        "is_active": True,
        # Login blocks trainers pending approval unless this is True
        "is_approved": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    members = [
        {
            "_id": member_ids[0],
            "email": "member1@gym.com",
            "name": "Member One",
            "password_hash": password_hash,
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
            "password_hash": password_hash,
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
            "password_hash": password_hash,
            "phone_number": "+3333333333",
            "role": "member",
            "assigned_trainer": trainer_id,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
    ]

    await db.users.insert_one(admin)
    await db.users.insert_one(trainer)
    await db.users.insert_many(members)

    print("✅ Data seeded successfully!")
    print("\nAdmin:")
    print("  Email: admin@gym.com")
    print("  Password: password123")
    print("\nTrainer:")
    print("  Email: trainer1@gym.com")
    print("  Password: password123")
    print("\nMembers:")
    for i, m in enumerate(members, 1):
        print(f"  {i}. {m['email']} - {m['name']}")

    client.close()


asyncio.run(seed_data())

