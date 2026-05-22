import asyncio
from motor import motor_asyncio
from bson import ObjectId
from datetime import datetime

async def seed_data():
    client = motor_asyncio.AsyncIOMotorClient("mongodb://localhost:27017")
    db = client.gym_db
    
    # Clear existing data
    await db.users.delete_many({})
    
    trainer_id = ObjectId()
    member_ids = [ObjectId() for _ in range(3)]
    
    # Create trainer (with simple hash for testing)
    trainer = {
        "_id": trainer_id,
        "email": "trainer1@gym.com",
        "name": "Trainer One",
        "password_hash": "$2b$12$R9h7cIPz0gi.URNNUCFH2OPST9/PgBkqquzi.Ss7KIUgO2t0jKMDa",  # password123
        "phone_number": "+1234567890",
        "role": "trainer",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    
    # Create members
    members = [
        {
            "_id": member_ids[0],
            "email": "member1@gym.com",
            "name": "Member One",
            "password_hash": "$2b$12$R9h7cIPz0gi.URNNUCFH2OPST9/PgBkqquzi.Ss7KIUgO2t0jKMDa",
            "phone_number": "+1111111111",
            "role": "member",
            "assigned_trainer": trainer_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "_id": member_ids[1],
            "email": "member2@gym.com",
            "name": "Member Two",
            "password_hash": "$2b$12$R9h7cIPz0gi.URNNUCFH2OPST9/PgBkqquzi.Ss7KIUgO2t0jKMDa",
            "phone_number": "+2222222222",
            "role": "member",
            "assigned_trainer": trainer_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "_id": member_ids[2],
            "email": "member3@gym.com",
            "name": "Member Three",
            "password_hash": "$2b$12$R9h7cIPz0gi.URNNUCFH2OPST9/PgBkqquzi.Ss7KIUgO2t0jKMDa",
            "phone_number": "+3333333333",
            "role": "member",
            "assigned_trainer": trainer_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
    ]
    
    await db.users.insert_one(trainer)
    await db.users.insert_many(members)
    
    print("✅ Data seeded successfully!")
    print(f"\nTrainer:")
    print(f"  Email: trainer1@gym.com")
    print(f"  Password: password123")
    print(f"\nMembers:")
    for i, m in enumerate(members, 1):
        print(f"  {i}. {m['email']} - {m['name']}")
    
    client.close()

asyncio.run(seed_data())
