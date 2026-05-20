from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.no_info_after_validator_function(
            cls.validate,
            core_schema.str_schema(),
            serialization=core_schema.to_string_ser_schema(),
        )

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)


class MembershipPlan(BaseModel):
    tier: str  # standard, premium, elite
    duration: str  # monthly, yearly
    amount: float
    valid_till: datetime
    is_active: bool = True
    features: Optional[dict] = None
    purchased_at: Optional[datetime] = None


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


class User(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    role: str  # admin, trainer, member
    name: str
    email: str
    phone_number: Optional[str] = None
    profile_picture_url: Optional[str] = None
    email_verified: bool = False
    email_verified_at: Optional[datetime] = None
    password_hash: str
    email_verification_token_hash: Optional[str] = None
    email_verification_expires_at: Optional[datetime] = None
    password_reset_token_hash: Optional[str] = None
    password_reset_expires_at: Optional[datetime] = None
    membership_plan: Optional[MembershipPlan] = None
    assigned_trainer: Optional[PyObjectId] = None
    medical_profile: Optional[MedicalProfile] = None
    physical_stats: Optional[PhysicalStats] = None
    emergency_contact: Optional[EmergencyContact] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = None
    is_deleted: bool = False

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
