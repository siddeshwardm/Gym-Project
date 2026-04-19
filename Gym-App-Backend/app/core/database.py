from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient

from .config import settings

_client: AsyncIOMotorClient | None = None
_database = None


def _build_client() -> AsyncIOMotorClient:
    mongodb_url = settings.mongodb_url

    kwargs: dict = {
        # Keep these modest so local dev doesn't hang forever if DB is down.
        "serverSelectionTimeoutMS": 5000,
        "connectTimeoutMS": 5000,
        "socketTimeoutMS": 5000,
    }

    # Only force TLS for Atlas/SRV-style URLs. Local MongoDB typically does not use TLS.
    if mongodb_url.startswith("mongodb+srv://"):
        kwargs["tls"] = True
        kwargs["tlsAllowInvalidCertificates"] = False

    return AsyncIOMotorClient(mongodb_url, **kwargs)


async def get_database():
    global _client, _database

    if _client is None:
        _client = _build_client()
        _database = _client[settings.database_name]

    return _database


async def close_database():
    global _client, _database

    if _client is not None:
        _client.close()

    _client = None
    _database = None


async def test_connection() -> bool:
    """Test MongoDB connection."""
    try:
        db = await get_database()
        await db.command("ping")
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False
