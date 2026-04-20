import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime

async def test():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client.gym_db
    
    # Get the newly created user (test2@test.com)
    user = await db.users.find_one({"email": "test2@test.com"})
    if user:
        user_id = user["_id"]
        print(f"Found user: {user['email']} with ID: {user_id}")
        
        # Insert a test notification
        result = await db.notifications.insert_one({
            "member_id": user_id,
            "title": "Welcome to Gym App",
            "message": "Welcome! Your account is ready to use.",
            "type": "info",
            "is_read": False,
            "action_url": None,
            "created_at": datetime.utcnow()
        })
        print(f"Inserted notification: {result.inserted_id}")
    else:
        print("User not found")
    
    client.close()

asyncio.run(test())
