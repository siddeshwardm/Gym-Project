import asyncio
from motor import motor_asyncio
from bson import ObjectId
from datetime import datetime
import hashlib
import bcrypt

async def restore_user_accounts():
    """Restore old user accounts with correct password hashing"""
    client = motor_asyncio.AsyncIOMotorClient("mongodb+srv://varahifarmscom:2gSCA36w6jeAA5um@cluster0.gkfxcq3.mongodb.net/?retryWrites=true&w=majority&ssl=true&tlsAllowInvalidCertificates=false")
    db = client.gym_management
    
    print("🔄 Restoring your old accounts...\n")
    
    # Function to hash password correctly (matching backend security.py)
    def get_password_hash(password: str) -> str:
        password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        password_bytes = password_hash.encode('utf-8')[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    # Hash the passwords
    prasanna_hash = get_password_hash("sannya123")
    shankar_hash = get_password_hash("shankar123")
    
    # Create account IDs
    prasanna_id = ObjectId()
    shankar_id = ObjectId()
    
    # Prasanna - Trainer/Admin account
    prasanna_account = {
        "_id": prasanna_id,
        "email": "prasanna@gmail.com",
        "name": "Prasanna",
        "password_hash": prasanna_hash,
        "phone_number": "+91-9000000001",
        "role": "trainer",  # Adjust role as needed (admin/trainer/member)
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    
    # Shankar - Admin/Trainer account
    shankar_account = {
        "_id": shankar_id,
        "email": "shankar@gmail.com",
        "name": "Shankar",
        "password_hash": shankar_hash,
        "phone_number": "+91-9000000002",
        "role": "admin",  # Adjust role as needed (admin/trainer/member)
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    
    try:
        # Check if accounts already exist
        prasanna_exists = await db.users.find_one({"email": "prasanna@gmail.com"})
        shankar_exists = await db.users.find_one({"email": "shankar@gmail.com"})
        
        if prasanna_exists:
            print("✏️  Updating Prasanna's account...")
            await db.users.update_one(
                {"email": "prasanna@gmail.com"},
                {"$set": prasanna_account}
            )
        else:
            print("➕ Creating Prasanna's account...")
            await db.users.insert_one(prasanna_account)
        
        if shankar_exists:
            print("✏️  Updating Shankar's account...")
            await db.users.update_one(
                {"email": "shankar@gmail.com"},
                {"$set": shankar_account}
            )
        else:
            print("➕ Creating Shankar's account...")
            await db.users.insert_one(shankar_account)
        
        print("\n" + "=" * 50)
        print("✅ ACCOUNTS RESTORED SUCCESSFULLY!")
        print("=" * 50)
        
        print("\n👤 Prasanna's Account")
        print("  Email: prasanna@gmail.com")
        print("  Password: sannya123")
        print("  Role: Trainer")
        
        print("\n👤 Shankar's Account")
        print("  Email: shankar@gmail.com")
        print("  Password: shankar123")
        print("  Role: Admin")
        
        print("\n✨ You can now log in with your old credentials!\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(restore_user_accounts())
