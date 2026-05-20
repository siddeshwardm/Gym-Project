from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime


class MedicalProfile(BaseModel):
    medical_conditions: list[str] = []
    current_medications: str = ""
    allergies: str = ""
    injuries: list[str] = []


class PhysicalStats(BaseModel):
    height: float = 0
    weight: float = 0
    blood_group: str = ""
    date_of_birth: str = ""
    gender: str = ""


class EmergencyContact(BaseModel):
    full_name: str = ""
    phone_number: str = ""
    relationship: str = ""


class UserCreate(BaseModel):
    role: str
    name: str
    email: EmailStr
    phone_number: Optional[str] = None
    password: str
    assigned_trainer: Optional[str] = None

    @field_validator('phone_number')
    @classmethod
    def validate_phone_number(cls, v):
        if v is not None and v.strip():
            # Remove spaces and dashes for validation
            cleaned = v.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
            if not cleaned.isdigit() or len(cleaned) < 10:
                raise ValueError('Phone number must be at least 10 digits')
        return v


class UserLogin(BaseModel):
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    password: str

    @field_validator('phone_number')
    @classmethod
    def validate_login_identifier(cls, v, info):
        email = info.data.get('email')
        if not email and not v:
            raise ValueError('Either email or phone_number must be provided')
        return v


class UserResponse(BaseModel):
    id: str
    role: str
    name: str
    email: str
    phone_number: Optional[str] = None
    profile_picture_url: Optional[str] = None
    email_verified: bool = False
    membership_plan: Optional[dict] = None
    assigned_trainer: Optional[str] = None
    medical_profile: Optional[MedicalProfile] = None
    physical_stats: Optional[PhysicalStats] = None
    emergency_contact: Optional[EmergencyContact] = None
    is_active: bool
    created_at: datetime
    deleted_at: Optional[datetime] = None


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str
    reset_token: Optional[str] = None


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


class ResetPasswordResponse(BaseModel):
    message: str


class VerifyEmailResponse(BaseModel):
    message: str


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    phone_number: Optional[str] = None
    profile_picture_url: Optional[str] = None
    medical_profile: Optional[MedicalProfile] = None
    physical_stats: Optional[PhysicalStats] = None
    emergency_contact: Optional[EmergencyContact] = None

    @field_validator('phone_number')
    @classmethod
    def validate_phone_number(cls, v):
        if v is not None and v.strip():
            cleaned = v.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
            if not cleaned.isdigit() or len(cleaned) < 10:
                raise ValueError('Phone number must be at least 10 digits')
        return v


class MembershipPlanCreate(BaseModel):
    tier: str  # standard, premium, elite
    duration: str  # monthly, yearly


class MembershipPlanUpdate(BaseModel):
    member_id: str
    tier: str  # standard, premium, elite
    duration: str  # monthly, yearly


class MembershipPricingResponse(BaseModel):
    tier: str
    duration: str
    months: int
    base_monthly_price: float
    base_amount: float
    discount_percentage: float
    discount_amount: float
    final_amount: float
    valid_until: datetime
    breakdown: dict
    features: dict


class MembershipComparisonResponse(BaseModel):
    tier: str
    monthly_option: dict
    yearly_option: dict
    savings: dict
