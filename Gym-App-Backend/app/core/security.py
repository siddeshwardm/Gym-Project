from datetime import datetime, timedelta
from typing import Optional
import hashlib
import bcrypt
import secrets
from jose import JWTError, jwt
from .config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a stored bcrypt hash.

    This project currently supports two formats:
    - Current format: bcrypt(sha256(password)) (see get_password_hash)
    - Legacy/dev format: bcrypt(password) (used by some seed scripts)
    """
    if not plain_password or not hashed_password:
        return False

    try:
        hashed_bytes = hashed_password.encode("utf-8")
    except Exception:
        return False

    # Preferred: SHA-256 prehash then bcrypt (current behavior)
    try:
        password_hash = hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
        password_bytes = password_hash.encode("utf-8")[:72]
        if bcrypt.checkpw(password_bytes, hashed_bytes):
            return True
    except Exception:
        # Fall through to legacy check
        pass

    # Fallback: direct bcrypt(password) for older seeded accounts
    try:
        legacy_bytes = plain_password.encode("utf-8")[:72]
        return bcrypt.checkpw(legacy_bytes, hashed_bytes)
    except Exception:
        return False


def get_password_hash(password: str) -> str:
    # Pre-hash the password with SHA-256 to handle bcrypt's 72-byte limitation
    password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
    # Convert to bytes and ensure within 72-byte limit
    password_bytes = password_hash.encode('utf-8')[:72]
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expire_minutes)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError:
        return None


def generate_one_time_token(length: int = 32) -> str:
    return secrets.token_urlsafe(length)


def hash_one_time_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
