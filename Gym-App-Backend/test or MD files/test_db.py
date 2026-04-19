import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

async def test_mongodb_connection():
    """Test MongoDB Atlas connection"""
    mongodb_url = os.getenv("MONGODB_URL")
    print(f"Testing connection to: {mongodb_url[:50]}...")

    try:
        # Create client with SSL settings
        client = AsyncIOMotorClient(
            mongodb_url,
            tls=True,
            tlsAllowInvalidCertificates=False,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=10000
        )

        # Test connection
        await client.admin.command('ping')
        print("✅ MongoDB connection successful!")

        # Test database access
        db = client.gym_management
        collections = await db.list_collection_names()
        print(f"📁 Available collections: {collections}")

        client.close()
        return True

    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_mongodb_connection())