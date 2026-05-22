from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from pydantic import BaseModel, Field, model_validator
from bson import ObjectId
from app.core.database import get_database
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    generate_one_time_token,
    hash_one_time_token,
)
from app.core.config import settings
from app.core.email_service import EmailService
from app.schemas import (
    UserCreate,
    UserLogin,
    UserResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    ResetPasswordRequest,
    ResetPasswordResponse,
    VerifyEmailResponse,
)
from app.models import User
from app.utils.dependencies import get_current_user
from app.utils.helpers import convert_objectid_to_str
from typing import Any

router = APIRouter(prefix="/auth", tags=["Authentication"])

class ChangePasswordRequest(BaseModel):
    new_password: str = Field(..., min_length=6)
    confirm_password: str = Field(..., min_length=6)

    @model_validator(mode='after')
    def check_passwords_match(self) -> 'ChangePasswordRequest':
        if self.new_password != self.confirm_password:
            raise ValueError("New passwords do not match")
        return self

class ProfileUpdateRequest(BaseModel):
    name: str | None = None
    phone_number: str | None = None
    profile_picture_url: str | None = None
    bio: str | None = None
    address: str | None = None
    medical_profile: dict | None = None
    physical_profile: dict | None = None
    emergency_contact: dict | None = None


def _to_user_response(user_data: Any) -> dict:
    # Extract data whether it's a Pydantic model or a raw MongoDB dictionary
    if isinstance(user_data, dict):
        data = user_data
        user_id = str(user_data.get("_id") or user_data.get("id"))
    else:
        data = user_data.model_dump() if hasattr(user_data, "model_dump") else user_data.dict()
        user_id = str(user_data.id)

    # Return a dictionary directly to prevent Pydantic from stripping "extra" fields like bio/address
    return {
        "id": user_id,
        "role": data.get("role"),
        "name": data.get("name"),
        "email": data.get("email"),
        "phone_number": data.get("phone_number"),
        "profile_picture_url": data.get("profile_picture_url"),
        "email_verified": data.get("email_verified", False),
        "bio": data.get("bio") or "",
        "address": data.get("address") or "",
        "membership_plan": data.get("membership_plan"),
        "medical_profile": data.get("medical_profile") or {},
        "physical_profile": data.get("physical_profile") or {},
        "emergency_contact": data.get("emergency_contact") or {},
        "assigned_trainer": str(data.get("assigned_trainer")) if data.get("assigned_trainer") else None,
        "is_approved": data.get("is_approved", True),
        "is_active": data.get("is_active", True),
        "created_at": data.get("created_at") or datetime.now(timezone.utc).replace(tzinfo=None),
        "deleted_at": data.get("deleted_at"),
    }


@router.post("/signup")
async def signup(user_data: UserCreate, db=Depends(get_database)):
    # Check if email already exists
    email_lower = user_data.email.lower().strip()
    
    existing_user = await db.users.find_one({"email": email_lower})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check if phone number already exists (if provided)
    if user_data.phone_number:
        existing_phone = await db.users.find_one({"phone_number": user_data.phone_number})
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Phone number already registered"
            )

    if user_data.role not in ["admin", "trainer", "member"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role. Must be admin, trainer, or member"
        )

    hashed_password = get_password_hash(user_data.password)
    verification_token = generate_one_time_token()
    verification_token_hash = hash_one_time_token(verification_token)

    user_dict = {
        "role": user_data.role,
        "name": user_data.name,
        "email": email_lower,
        "phone_number": user_data.phone_number,
        "profile_picture_url": None,
        "bio": None,
        "address": None,
        "email_verified": False,
        "email_verified_at": None,
        "password_hash": hashed_password,
        "email_verification_token_hash": verification_token_hash,
        "email_verification_expires_at": datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=48),
        "password_reset_token_hash": None,
        "password_reset_expires_at": None,
        "is_deleted": False,
        "deleted_at": None,
        "is_active": True,
        "created_at": datetime.now(timezone.utc).replace(tzinfo=None),
        "is_approved": user_data.role != "trainer"
    }

    if user_data.assigned_trainer:
        user_dict["assigned_trainer"] = ObjectId(user_data.assigned_trainer)

    result = await db.users.insert_one(user_dict)

    created_user = await db.users.find_one({"_id": result.inserted_id})
    # Convert ObjectId fields to strings for Pydantic validation
    created_user = convert_objectid_to_str(created_user)
    user = User(**created_user)

    # Create a welcome notification for the new user
    welcome_message = "Your account has been successfully created. Start tracking your fitness journey today!"
    if user_data.role == "trainer":
        welcome_message = "Your trainer account has been created and is pending admin approval. You will be notified once approved."

    await db.notifications.insert_one({
        "member_id": result.inserted_id,
        "title": "Welcome to Gym App!",
        "message": welcome_message,
        "type": "info",
        "is_read": False,
        "action_url": None,
        "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
    })

    # Notify admins about the new member registration
    admins = await db.users.find({"role": "admin", "is_active": True}).to_list(length=None)
    for admin in admins:
        notification_type = "new_member" if user_data.role == "member" else "pending_approval"
        title = "New Member Joined" if user_data.role == "member" else "Trainer Approval Needed"
        message = f"{user_data.name} has registered as a {user_data.role}."
        if user_data.role == "trainer":
            message += " This account requires administrator approval before they can log in."

        await db.notifications.insert_one({
            "member_id": admin["_id"],
            "title": title,
            "message": message,
            "type": notification_type,
            "is_read": False,
            "created_at": datetime.now(timezone.utc).replace(tzinfo=None)
        })

    # Create access token for new user (only if not a trainer awaiting approval)
    access_token = None
    message = "Your account has been successfully created."
    
    if user_data.role != "trainer":
        access_token = create_access_token(data={"sub": str(user.id)})
    else:
        message = "Your trainer account has been created and is pending administrator approval. Please wait for an administrator to approve your account before logging in."

    # Token is intended to be emailed; optionally return it for local/dev use.
    response = _to_user_response(user)
    if settings.return_dev_tokens:
        response["email_verification_token"] = verification_token
    
    result = {
        "user": response,
        "message": message
    }
    
    if access_token:
        result["access_token"] = access_token
        result["token_type"] = "bearer"
        
    return result


@router.post("/login")
async def login(user_credentials: UserLogin, db=Depends(get_database)):
    # Build query to find user by email OR phone number
    query = {}
    if user_credentials.email:
        query["email"] = user_credentials.email.lower().strip()
    elif user_credentials.phone_number:
        query["phone_number"] = user_credentials.phone_number
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either email or phone number must be provided"
        )

    user_data = await db.users.find_one(query)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect credentials"
        )

    # Get approval status directly from the raw data to ensure accuracy
    is_approved = user_data.get("is_approved", False)

    # Convert ObjectId fields to strings for Pydantic validation
    user_data = convert_objectid_to_str(user_data)
    user = User(**user_data)
    if not verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect credentials"
        )

    if getattr(user, "is_deleted", False) or getattr(user, "deleted_at", None):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is deleted"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is disabled"
        )

    if user.role == "trainer" and not is_approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your trainer account is pending admin approval. Please contact the administrator."
        )

    access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": _to_user_response(user)
    }


@router.get("/me", response_model=Any)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    # Fetch fresh data from DB to ensure bio and address are included
    user_data = await db.users.find_one({"_id": ObjectId(str(current_user.id))})
    return _to_user_response(user_data)


@router.get("/trainer/me", response_model=Any)
async def get_trainer_profile(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """Get trainer's own profile with all details"""
    if current_user.role != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Trainer access required"
        )
    user_data = await db.users.find_one({"_id": ObjectId(str(current_user.id))})
    return _to_user_response(user_data)


@router.patch("/me", response_model=Any)
async def update_profile(
    request: Request,
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database),
):
    updates: dict = {}
    json_data = await request.json()

    if payload.name is not None:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Name cannot be empty")
        updates["name"] = name

    if payload.phone_number is not None:
        phone = payload.phone_number.strip() if payload.phone_number else None
        if phone:
            existing_phone = await db.users.find_one(
                {"phone_number": phone, "_id": {"$ne": ObjectId(str(current_user.id))}}
            )
            if existing_phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Phone number already registered",
                )
        updates["phone_number"] = phone

    if payload.profile_picture_url is not None:
        updates["profile_picture_url"] = payload.profile_picture_url.strip() or None

    if "bio" in json_data:
        updates["bio"] = str(json_data["bio"]).strip()
    if "address" in json_data:
        updates["address"] = str(json_data["address"]).strip()

    if "medical_profile" in json_data:
        updates["medical_profile"] = json_data["medical_profile"] or {}
    if "physical_profile" in json_data:
        updates["physical_profile"] = json_data["physical_profile"] or {}
    if "emergency_contact" in json_data:
        updates["emergency_contact"] = json_data["emergency_contact"] or {}

    if not updates:
        return _to_user_response(current_user)

    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": updates},
    )

    updated = await db.users.find_one({"_id": ObjectId(str(current_user.id))})
    return _to_user_response(updated)


@router.patch("/trainer/me", response_model=Any)
async def update_trainer_profile(
    request: Request,
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database),
):
    """Update trainer's own profile"""
    if current_user.role != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Trainer access required"
        )
    updates: dict = {}
    json_data = await request.json()

    if payload.name is not None:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Name cannot be empty")
        updates["name"] = name

    if payload.phone_number is not None:
        phone = payload.phone_number.strip() if payload.phone_number else None
        if phone:
            existing_phone = await db.users.find_one(
                {"phone_number": phone, "_id": {"$ne": ObjectId(str(current_user.id))}}
            )
            if existing_phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Phone number already registered",
                )
        updates["phone_number"] = phone

    if payload.profile_picture_url is not None:
        updates["profile_picture_url"] = payload.profile_picture_url.strip() or None

    if "bio" in json_data:
        updates["bio"] = str(json_data["bio"]).strip()
    if "address" in json_data:
        updates["address"] = str(json_data["address"]).strip()

    if "medical_profile" in json_data:
        updates["medical_profile"] = json_data["medical_profile"] or {}
    if "physical_profile" in json_data:
        updates["physical_profile"] = json_data["physical_profile"] or {}
    if "emergency_contact" in json_data:
        updates["emergency_contact"] = json_data["emergency_contact"] or {}

    if not updates:
        return _to_user_response(current_user)

    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": updates},
    )

    updated = await db.users.find_one({"_id": ObjectId(str(current_user.id))})
    return _to_user_response(updated)


@router.delete("/me")
async def delete_my_account(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database),
):
    """
    Soft-delete the account and scrub PII (GDPR/CCPA-friendly) while keeping referential integrity.
    """
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    deleted_email = f"deleted_{str(current_user.id)}@example.invalid"
    scrubbed_password = get_password_hash(generate_one_time_token())

    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": {
            "is_active": False,
            "is_deleted": True,
            "deleted_at": now,
            "name": "Deleted User",
            "email": deleted_email,
            "phone_number": None,
            "profile_picture_url": None,
            "email_verified": False,
            "email_verified_at": None,
            "password_hash": scrubbed_password,
        }, "$unset": {
            "email_verification_token_hash": "",
            "email_verification_expires_at": "",
            "password_reset_token_hash": "",
            "password_reset_expires_at": "",
        }},
    )

    return {"message": "Account deleted."}


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(payload: ForgotPasswordRequest, db=Depends(get_database)):
    """
    Creates a one-time password reset token and sends it via email.
    """
    user_data = await db.users.find_one({"email": payload.email.lower().strip()})

    # Always respond with a generic message to avoid account enumeration.
    response: dict = {"message": "If the account exists, password reset instructions have been sent."}

    if not user_data:
        return response

    user_data = convert_objectid_to_str(user_data)
    user = User(**user_data)

    if getattr(user, "is_deleted", False) or not user.is_active:
        return response

    reset_token = generate_one_time_token()
    reset_token_hash = hash_one_time_token(reset_token)

    await db.users.update_one(
        {"_id": ObjectId(str(user.id))},
        {"$set": {
            "password_reset_token_hash": reset_token_hash,
            "password_reset_expires_at": datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=30),
        }},
    )

    # Send email with reset token
    try:
        email_sent = EmailService.send_password_reset_email(
            recipient_email=user.email,
            reset_token=reset_token,
            recipient_name=user.name
        )
        if email_sent:
            print(f"Password reset email sent to {user.email}")
        else:
            print(f"Failed to send password reset email to {user.email}")
    except Exception as e:
        print(f"Email service error: {str(e)}")

    if settings.return_dev_tokens:
        response["reset_token"] = reset_token

    return response


@router.put("/change-password")
async def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    """
    Securely change the logged-in user's password with validation.
    """
    # Pydantic validation in ChangePasswordRequest will handle required fields and matching passwords
    new_password = payload.new_password

    # Fetch full user document to ensure we have the password_hash for validation
    user_doc = await db.users.find_one({"_id": ObjectId(str(current_user.id))})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")

    if verify_password(new_password, user_doc.get("password_hash")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password should not be the same as the current password."
        )

    hashed_password = get_password_hash(new_password)
    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": {"password_hash": hashed_password}},
    )

    return {"message": "Password updated successfully."}


@router.post("/verify-reset-token")
async def verify_reset_token(payload: dict, db=Depends(get_database)):
    """Verify if a password reset token is valid without consuming it"""
    token = payload.get("token")
    if not token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token is required")
    
    token_hash = hash_one_time_token(token)
    
    user_data = await db.users.find_one({"password_reset_token_hash": token_hash})
    if not user_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")
    
    user_data = convert_objectid_to_str(user_data)
    user = User(**user_data)
    
    expires_at = getattr(user, "password_reset_expires_at", None)
    if not expires_at or expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")
    
    if getattr(user, "is_deleted", False) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")
    
    return {"message": "Token is valid"}


@router.post("/reset-password", response_model=ResetPasswordResponse)
async def reset_password(payload: ResetPasswordRequest, db=Depends(get_database)):
    token_hash = hash_one_time_token(payload.token)

    user_data = await db.users.find_one({"password_reset_token_hash": token_hash})
    if not user_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    user_data = convert_objectid_to_str(user_data)
    user = User(**user_data)

    expires_at = getattr(user, "password_reset_expires_at", None)
    if not expires_at or expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    if getattr(user, "is_deleted", False) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    new_hash = get_password_hash(payload.new_password)
    await db.users.update_one(
        {"_id": ObjectId(str(user.id))},
        {"$set": {"password_hash": new_hash}, "$unset": {"password_reset_token_hash": "", "password_reset_expires_at": ""}},
    )

    return {"message": "Password has been reset successfully."}


@router.get("/verify-email/{token}", response_model=VerifyEmailResponse)
async def verify_email(token: str, db=Depends(get_database)):
    token_hash = hash_one_time_token(token)
    user_data = await db.users.find_one({"email_verification_token_hash": token_hash})
    if not user_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    user_data = convert_objectid_to_str(user_data)
    user = User(**user_data)

    expires_at = getattr(user, "email_verification_expires_at", None)
    if not expires_at or expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    if getattr(user, "is_deleted", False) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    await db.users.update_one(
        {"_id": ObjectId(str(user.id))},
        {"$set": {"email_verified": True, "email_verified_at": datetime.now(timezone.utc).replace(tzinfo=None)},
         "$unset": {"email_verification_token_hash": "", "email_verification_expires_at": ""}},
    )

    return {"message": "Email verified successfully."}
