from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime
from enum import Enum

class MemberStatus(str, Enum):
    """Member status enum."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    VISITOR = "visitor"
    BAPTIZED = "baptized"
    TRANSFERRED = "transferred"
    DECEASED = "deceased"

class Gender(str, Enum):
    """Gender enum."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class MemberBase(BaseModel):
    """Base Member schema with common fields."""
    membership_date: Optional[date] = Field(None, description="Date of membership")
    baptism_date: Optional[date] = Field(None, description="Date of baptism")
    status: MemberStatus = Field(MemberStatus.ACTIVE, description="Member status")
    gender: Optional[Gender] = Field(None, description="Gender")
    birth_date: Optional[date] = Field(None, description="Date of birth")
    address: Optional[str] = Field(None, description="Address")
    city: Optional[str] = Field(None, max_length=100, description="City")
    state: Optional[str] = Field(None, max_length=100, description="State")
    postal_code: Optional[str] = Field(None, max_length=20, description="Postal code")
    country: Optional[str] = Field(None, max_length=100, description="Country")
    occupation: Optional[str] = Field(None, max_length=100, description="Occupation")
    marital_status: Optional[str] = Field(None, max_length=50, description="Marital status")
    spouse_name: Optional[str] = Field(None, max_length=100, description="Spouse name")
    children_count: Optional[int] = Field(None, ge=0, description="Number of children")
    emergency_contact_name: Optional[str] = Field(None, max_length=100, description="Emergency contact name")
    emergency_contact_phone: Optional[str] = Field(None, max_length=50, description="Emergency contact phone")
    emergency_contact_relationship: Optional[str] = Field(None, max_length=100, description="Emergency contact relationship")
    medical_notes: Optional[str] = Field(None, description="Medical notes")
    spiritual_notes: Optional[str] = Field(None, description="Spiritual notes")
    ministry_involvement: Optional[str] = Field(None, description="Ministry involvement")
    skills: Optional[str] = Field(None, description="Skills and abilities")
    interests: Optional[str] = Field(None, description="Interests and hobbies")
    baptism_location: Optional[str] = Field(None, max_length=255, description="Baptism location")
    baptism_minister: Optional[str] = Field(None, max_length=100, description="Baptism minister")
    previous_church: Optional[str] = Field(None, max_length=255, description="Previous church")
    transfer_date: Optional[date] = Field(None, description="Transfer date")
    notes: Optional[str] = Field(None, description="General notes")
    profile_picture_url: Optional[str] = Field(None, description="Profile picture URL")

    @field_validator('birth_date')
    @classmethod
    def validate_birth_date(cls, v):
        """Validate birth date is not in the future."""
        if v and v > date.today():
            raise ValueError('Birth date cannot be in the future')
        return v

    @field_validator('membership_date')
    @classmethod
    def validate_membership_date(cls, v):
        """Validate membership date is not in the future."""
        if v and v > date.today():
            raise ValueError('Membership date cannot be in the future')
        return v

    @field_validator('baptism_date')
    @classmethod
    def validate_baptism_date(cls, v):
        """Validate baptism date is not in the future."""
        if v and v > date.today():
            raise ValueError('Baptism date cannot be in the future')
        return v

class MemberCreate(MemberBase):
    """Schema for creating a new member."""
    user_id: int = Field(..., description="Associated user ID")
    church_id: int = Field(..., description="Church ID")

class MemberUpdate(BaseModel):
    """Schema for updating a member."""
    membership_date: Optional[date] = Field(None, description="Date of membership")
    baptism_date: Optional[date] = Field(None, description="Date of baptism")
    status: Optional[MemberStatus] = Field(None, description="Member status")
    gender: Optional[Gender] = Field(None, description="Gender")
    birth_date: Optional[date] = Field(None, description="Date of birth")
    address: Optional[str] = Field(None, description="Address")
    city: Optional[str] = Field(None, max_length=100, description="City")
    state: Optional[str] = Field(None, max_length=100, description="State")
    postal_code: Optional[str] = Field(None, max_length=20, description="Postal code")
    country: Optional[str] = Field(None, max_length=100, description="Country")
    occupation: Optional[str] = Field(None, max_length=100, description="Occupation")
    marital_status: Optional[str] = Field(None, max_length=50, description="Marital status")
    spouse_name: Optional[str] = Field(None, max_length=100, description="Spouse name")
    children_count: Optional[int] = Field(None, ge=0, description="Number of children")
    emergency_contact_name: Optional[str] = Field(None, max_length=100, description="Emergency contact name")
    emergency_contact_phone: Optional[str] = Field(None, max_length=50, description="Emergency contact phone")
    emergency_contact_relationship: Optional[str] = Field(None, max_length=100, description="Emergency contact relationship")
    medical_notes: Optional[str] = Field(None, description="Medical notes")
    spiritual_notes: Optional[str] = Field(None, description="Spiritual notes")
    ministry_involvement: Optional[str] = Field(None, description="Ministry involvement")
    skills: Optional[str] = Field(None, description="Skills and abilities")
    interests: Optional[str] = Field(None, description="Interests and hobbies")
    baptism_location: Optional[str] = Field(None, max_length=255, description="Baptism location")
    baptism_minister: Optional[str] = Field(None, max_length=100, description="Baptism minister")
    previous_church: Optional[str] = Field(None, max_length=255, description="Previous church")
    transfer_date: Optional[date] = Field(None, description="Transfer date")
    notes: Optional[str] = Field(None, description="General notes")
    profile_picture_url: Optional[str] = Field(None, description="Profile picture URL")

class MemberResponse(MemberBase):
    """Schema for member response."""
    id: int
    user_id: int
    church_id: int
    is_baptized: bool
    created_at: datetime
    updated_at: datetime
    user_info: Optional[dict] = Field(None, description="Associated user information")

    class Config:
        from_attributes = True

class MemberList(BaseModel):
    """Schema for paginated member list."""
    members: List[MemberResponse]
    total: int
    page: int
    size: int
    pages: int

class MemberSummary(BaseModel):
    """Schema for member summary."""
    id: int
    user_id: int
    full_name: str
    email: str
    status: MemberStatus
    is_active: bool
    membership_date: Optional[date]

class MemberStats(BaseModel):
    """Schema for member statistics."""
    total_members: int
    active_members: int
    baptized_members: int
    visitors: int
    new_members_this_month: int
    members_by_status: dict
    members_by_gender: dict