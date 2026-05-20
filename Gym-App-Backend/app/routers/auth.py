from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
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
    ProfileUpdateRequest,
)
from app.models import User
from app.utils.dependencies import get_current_user
from app.utils.helpers import convert_objectid_to_str

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_user_response(user: User) -> UserResponse:
    return UserResponse(
        id=str(user.id),
        role=user.role,
        name=user.name,
        email=user.email,
        phone_number=user.phone_number,
        profile_picture_url=getattr(user, "profile_picture_url", None),
        email_verified=getattr(user, "email_verified", False),
        membership_plan=user.membership_plan.dict() if user.membership_plan else None,
        assigned_trainer=str(user.assigned_trainer) if user.assigned_trainer else None,
        medical_profile=(
            user.medical_profile.model_dump() if getattr(user, "medical_profile", None) else None
        ),
        physical_stats=(
            user.physical_stats.model_dump() if getattr(user, "physical_stats", None) else None
        ),
        emergency_contact=(
            user.emergency_contact.model_dump() if getattr(user, "emergency_contact", None) else None
        ),
        is_active=user.is_active,
        created_at=user.created_at,
        deleted_at=getattr(user, "deleted_at", None),
    )


@router.post("/signup")
async def signup(user_data: UserCreate, db=Depends(get_database)):
    # Check if email already exists
    existing_user = await db.users.find_one({"email": user_data.email})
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
        "email": user_data.email,
        "phone_number": user_data.phone_number,
        "profile_picture_url": None,
        "email_verified": False,
        "email_verified_at": None,
        "password_hash": hashed_password,
        "email_verification_token_hash": verification_token_hash,
        "email_verification_expires_at": datetime.utcnow() + timedelta(hours=48),
        "password_reset_token_hash": None,
        "password_reset_expires_at": None,
        "is_deleted": False,
        "deleted_at": None,
        "is_active": True
    }

    if user_data.assigned_trainer:
        user_dict["assigned_trainer"] = ObjectId(user_data.assigned_trainer)

    result = await db.users.insert_one(user_dict)

    created_user = await db.users.find_one({"_id": result.inserted_id})
    # Convert ObjectId fields to strings for Pydantic validation
    created_user = convert_objectid_to_str(created_user)
    user = User(**created_user)

    # Create a welcome notification for the new user
    await db.notifications.insert_one({
        "member_id": result.inserted_id,
        "title": "Welcome to Gym App!",
        "message": "Your account has been successfully created. Start tracking your fitness journey today!",
        "type": "info",
        "is_read": False,
        "action_url": None,
        "created_at": datetime.utcnow()
    })

    # Create access token for new user
    access_token = create_access_token(data={"sub": str(user.id)})

    # Token is intended to be emailed; optionally return it for local/dev use.
    response = _to_user_response(user).model_dump()
    if settings.return_dev_tokens:
        response["email_verification_token"] = verification_token
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": response
    }


@router.post("/login")
async def login(user_credentials: UserLogin, db=Depends(get_database)):
    # Build query to find user by email OR phone number
    query = {}
    if user_credentials.email:
        query["email"] = user_credentials.email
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

    access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": _to_user_response(user)
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return _to_user_response(current_user)


@router.get("/trainer/me", response_model=UserResponse)
async def get_trainer_profile(current_user: User = Depends(get_current_user)):
    """Get trainer's own profile with all details"""
    if current_user.role != "trainer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Trainer access required"
        )
    return _to_user_response(current_user)


@router.patch("/me", response_model=UserResponse)
async def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database),
):
    updates: dict = {}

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

    if payload.medical_profile is not None:
        updates["medical_profile"] = payload.medical_profile.model_dump()

    if payload.physical_stats is not None:
        updates["physical_stats"] = payload.physical_stats.model_dump()

    if payload.emergency_contact is not None:
        updates["emergency_contact"] = payload.emergency_contact.model_dump()

    if not updates:
        return _to_user_response(current_user)

    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": updates},
    )

    updated = await db.users.find_one({"_id": ObjectId(str(current_user.id))})
    updated = convert_objectid_to_str(updated)
    return _to_user_response(User(**updated))


@router.patch("/trainer/me", response_model=UserResponse)
async def update_trainer_profile(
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

    if payload.medical_profile is not None:
        updates["medical_profile"] = payload.medical_profile.model_dump()

    if payload.physical_stats is not None:
        updates["physical_stats"] = payload.physical_stats.model_dump()

    if payload.emergency_contact is not None:
        updates["emergency_contact"] = payload.emergency_contact.model_dump()

    if not updates:
        return _to_user_response(current_user)

    await db.users.update_one(
        {"_id": ObjectId(str(current_user.id))},
        {"$set": updates},
    )

    updated = await db.users.find_one({"_id": ObjectId(str(current_user.id))})
    updated = convert_objectid_to_str(updated)
    return _to_user_response(User(**updated))


@router.delete("/me")
async def delete_my_account(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database),
):
    """
    Soft-delete the account and scrub PII (GDPR/CCPA-friendly) while keeping referential integrity.
    """
    now = datetime.utcnow()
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
    user_data = await db.users.find_one({"email": payload.email})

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
            "password_reset_expires_at": datetime.utcnow() + timedelta(minutes=30),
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
    if not expires_at or expires_at < datetime.utcnow():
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
    if not expires_at or expires_at < datetime.utcnow():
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
    if not expires_at or expires_at < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    if getattr(user, "is_deleted", False) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    await db.users.update_one(
        {"_id": ObjectId(str(user.id))},
        {"$set": {"email_verified": True, "email_verified_at": datetime.utcnow()},
         "$unset": {"email_verification_token_hash": "", "email_verification_expires_at": ""}},
    )

    return {"message": "Email verified successfully."}
