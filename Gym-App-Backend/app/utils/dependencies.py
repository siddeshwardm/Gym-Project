from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from bson import ObjectId
from app.core.database import get_database
from app.core.security import verify_token
from app.models import User
from app.utils.helpers import convert_objectid_to_str

security = HTTPBearer()


async def get_current_user(token: str = Depends(security), db=Depends(get_database)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = verify_token(token.credentials)
    if payload is None:
        raise credentials_exception

    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    user_data = await db.users.find_one({"_id": ObjectId(user_id)})
    if user_data is None:
        raise credentials_exception

    # Convert ObjectId fields to strings for Pydantic validation
    user_data = convert_objectid_to_str(user_data)

    user = User(**user_data)
    if getattr(user, "is_deleted", False) or getattr(user, "deleted_at", None):
        raise credentials_exception
    if not user.is_active:
        raise credentials_exception

    return user


def require_role(role: str):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation requires {role} role"
            )
        return current_user
    return role_checker


def require_roles(roles: list):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation requires one of the following roles: {', '.join(roles)}"
            )
        return current_user
    return role_checker
