import asyncio
from motor.motor_asyncio import AsyncMotorClient

async def check_members():
    client = AsyncMotorClient("mongodb://localhost:27017")
    db = client.gym_db
    
    # First, find the trainer
    trainer = await db.users.find_one({"email": "trainer1@gym.com"})
    if trainer:
        print(f"Trainer found: {trainer['name']} (ID: {trainer['_id']})")
        
        # Find members assigned to this trainer
        members = await db.users.find({
            "assigned_trainer": trainer["_id"],
            "role": "member"
        }).to_list(length=None)
        
        print(f"\nMembers assigned to trainer: {len(members)}")
        for member in members:
            print(f"  - {member['name']} ({member['email']})")
        
        if len(members) == 0:
            print("\n⚠️  No members assigned to trainer. Checking all members:")
            all_members = await db.users.find({"role": "member"}).to_list(length=None)
            print(f"Total members in database: {len(all_members)}")
            for member in all_members[:5]:
                print(f"  - {member['name']} (assigned_trainer: {member.get('assigned_trainer', 'None')})")
    else:
        print("Trainer not found")
    
    client.close()

asyncio.run(check_members())
