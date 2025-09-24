from typing import Optional
from pydantic import BaseModel, Field, field_validator
from datetime import datetime

class ChurchBase(BaseModel):
    """Base Church schema with common fields."""
    name: str = Field(..., min_length=2, max_length=255, description="Church name")
    subdomain: str = Field(..., min_length=3, max_length=100, description="Unique subdomain")
    description: Optional[str] = Field(None, description="Church description")
    address: Optional[str] = Field(None, description="Church address")
    city: Optional[str] = Field(None, max_length=100, description="City")
    state: Optional[str] = Field(None, max_length=100, description="State/Province")
    country: Optional[str] = Field(None, max_length=100, description="Country")
    postal_code: Optional[str] = Field(None, max_length=20, description="Postal code")
    phone: Optional[str] = Field(None, max_length=50, description="Phone number")
    email: Optional[str] = Field(None, description="Email address")
    website: Optional[str] = Field(None, description="Website URL")
    logo_url: Optional[str] = Field(None, description="Logo URL")
    max_members: int = Field(100, gt=0, description="Maximum number of members")

    @field_validator('subdomain')
    @classmethod
    def validate_subdomain(cls, v):
        """Validate subdomain format."""
        import re
        v = v.lower()
        if not re.match(r'^[a-z0-9][a-z0-9-]*[a-z0-9]$', v):
            raise ValueError('Subdomain must contain only lowercase letters, numbers, and hyphens')
        return v

    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        """Validate email format."""
        if v and '@' not in v:
            raise ValueError('Invalid email format')
        return v

class ChurchCreate(ChurchBase):
    """Schema for creating a new church."""
    pass

class ChurchUpdate(BaseModel):
    """Schema for updating a church."""
    name: Optional[str] = Field(None, min_length=2, max_length=255, description="Church name")
    description: Optional[str] = Field(None, description="Church description")
    address: Optional[str] = Field(None, description="Church address")
    city: Optional[str] = Field(None, max_length=100, description="City")
    state: Optional[str] = Field(None, max_length=100, description="State/Province")
    country: Optional[str] = Field(None, max_length=100, description="Country")
    postal_code: Optional[str] = Field(None, max_length=20, description="Postal code")
    phone: Optional[str] = Field(None, max_length=50, description="Phone number")
    email: Optional[str] = Field(None, description="Email address")
    website: Optional[str] = Field(None, description="Website URL")
    logo_url: Optional[str] = Field(None, description="Logo URL")
    max_members: Optional[int] = Field(None, gt=0, description="Maximum number of members")
    is_active: Optional[bool] = Field(None, description="Church active status")

class ChurchResponse(ChurchBase):
    """Schema for church response."""
    id: int
    is_active: bool
    subscription_status: str
    subscription_ends_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ChurchRegistration(BaseModel):
    """Schema for church registration."""
    church: ChurchCreate
    admin_user: dict  # Will contain user registration details

class ChurchSettings(BaseModel):
    """Schema for church settings."""
    notification_settings: Optional[dict] = Field(None, description="Notification preferences")
    privacy_settings: Optional[dict] = Field(None, description="Privacy settings")
    feature_settings: Optional[dict] = Field(None, description="Feature toggles")
    custom_fields: Optional[dict] = Field(None, description="Custom field definitions")

class ChurchList(BaseModel):
    """Schema for paginated church list."""
    churches: list[ChurchResponse]
    total: int
    page: int
    size: int
    pages: int