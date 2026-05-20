from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.uri_parser import parse_uri

from .config import settings

_client: AsyncIOMotorClient | None = None
_database = None


def _resolve_database_name() -> str:
    if settings.database_name:
        return settings.database_name

    try:
        parsed = parse_uri(settings.mongodb_url)
        db = parsed.get("database")
        if db:
            return db
    except Exception:
        pass

    # Backwards-compatible fallback.
    return "gym_management"


def _build_client() -> AsyncIOMotorClient:
    mongodb_url = settings.mongodb_url

    # Helpful guardrail: a placeholder Atlas/SRV URL in `.env` will crash every
    # DB-backed endpoint (e.g. `/auth/login`) with a confusing PyMongo error.
    if mongodb_url.startswith("mongodb+srv://"):
        lower = mongodb_url.lower()
        if "your_cluster_host" in lower or "your_user" in lower or "your_password" in lower:
            raise ValueError(
                "Invalid MONGODB_URL: it still contains placeholder values. "
                "Update `Gym-App-Backend/.env` with a real MongoDB Atlas URL or use "
                "`mongodb://localhost:27017` for local development."
            )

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
        _database = _client[_resolve_database_name()]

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
