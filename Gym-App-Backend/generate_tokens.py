"""
Script to generate JWT tokens for test accounts
Run this to get API keys for Swagger authentication
"""
import asyncio
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.utils.helpers import convert_objectid_to_str
from app.models import User

async def generate_tokens():
    """Generate JWT tokens for test accounts"""
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.database_name]
    users_collection = db["users"]

    try:
        # Test accounts (from seed_test_users.py)
        test_accounts = [
            {"email": "admin@gym.com", "password": "admin123", "role": "admin"},
            {"email": "trainer1@gym.com", "password": "trainer123", "role": "trainer"},
            {"email": "trainer2@gym.com", "password": "trainer123", "role": "trainer"},
            {"email": "member1@gym.com", "password": "member123", "role": "member"},
            {"email": "member2@gym.com", "password": "member123", "role": "member"},
            {"email": "member3@gym.com", "password": "member123", "role": "member"},
            {"email": "member4@gym.com", "password": "member123", "role": "member"},
            {"email": "member5@gym.com", "password": "member123", "role": "member"},
            {"email": "member6@gym.com", "password": "member123", "role": "member"}
        ]

        print("🔑 Generating JWT Tokens for Test Accounts")
        print("=" * 60)
        
        for account in test_accounts:
            # Find user in database
            user_data = await users_collection.find_one({"email": account["email"]})
            
            if not user_data:
                print(f"❌ User {account['email']} not found in database")
                print("   Run 'python seed_test_users.py' first to create test users")
                continue
                
            # Convert ObjectId fields to strings
            user_data = convert_objectid_to_str(user_data)
            user = User(**user_data)
            
            # Verify password
            if not verify_password(account["password"], user.password_hash):
                print(f"❌ Invalid password for {account['email']}")
                continue
                
            # Generate JWT token
            access_token = create_access_token(data={"sub": str(user.id)})
            
            print(f"✅ {account['role'].upper()}: {account['email']}")
            print(f"   Token: {access_token}")
            print(f"   Role: {user.role}")
            print(f"   Name: {user.name}")
            print("-" * 60)

        print("\n📋 How to use in Swagger:")
        print("1. Click the 'Authorize' button (🔒) in Swagger UI")
        print("2. In the 'HTTPBearer' field, paste the token (without 'Bearer' prefix)")
        print("3. Click 'Authorize'")
        print("4. Now you can test protected endpoints!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(generate_tokens())