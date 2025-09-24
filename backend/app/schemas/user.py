from typing import Optional
from pydantic import BaseModel, Field, EmailStr, field_validator
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    """User roles enum."""
    SUPER_ADMIN = "super_admin"
    CHURCH_ADMIN = "church_admin"
    PASTOR = "pastor"
    MEMBER = "member"

class UserBase(BaseModel):
    """Base User schema with common fields."""
    email: EmailStr = Field(..., description="User email address")
    first_name: str = Field(..., min_length=1, max_length=100, description="First name")
    last_name: str = Field(..., min_length=1, max_length=100, description="Last name")
    phone: Optional[str] = Field(None, max_length=50, description="Phone number")

class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str = Field(..., min_length=8, description="User password")
    role: UserRole = Field(UserRole.MEMBER, description="User role")
    church_id: int = Field(..., description="Church ID")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

class UserUpdate(BaseModel):
    """Schema for updating a user."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100, description="First name")
    last_name: Optional[str] = Field(None, min_length=1, max_length=100, description="Last name")
    phone: Optional[str] = Field(None, max_length=50, description="Phone number")
    is_active: Optional[bool] = Field(None, description="User active status")
    role: Optional[UserRole] = Field(None, description="User role")

class UserPasswordUpdate(BaseModel):
    """Schema for updating user password."""
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")

    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v):
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    is_active: bool
    email_verified: bool
    role: UserRole
    last_login: Optional[datetime]
    church_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="User password")

class UserList(BaseModel):
    """Schema for paginated user list."""
    users: list[UserResponse]
    total: int
    page: int
    size: int
    pages: int

class UserProfile(BaseModel):
    """Schema for user profile."""
    user: UserResponse
    member_profile: Optional[dict] = Field(None, description="Member profile data if applicable")

class UserSummary(BaseModel):
    """Schema for user summary."""
    id: int
    email: str
    first_name: str
    last_name: str
    role: UserRole
    is_active: bool