from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, validator
from datetime import datetime

class PermissionBase(BaseModel):
    """Base schema for Permission."""
    name: str = Field(..., min_length=1, max_length=100, description="Permission name")
    description: Optional[str] = Field(None, max_length=255, description="Permission description")
    resource: str = Field(..., min_length=1, max_length=100, description="Resource this permission applies to")
    action: str = Field(..., min_length=1, max_length=100, description="Action this permission allows")

class PermissionCreate(PermissionBase):
    """Schema for creating a permission."""
    pass

class PermissionUpdate(BaseModel):
    """Schema for updating a permission."""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Permission name")
    description: Optional[str] = Field(None, max_length=255, description="Permission description")
    resource: Optional[str] = Field(None, min_length=1, max_length=100, description="Resource this permission applies to")
    action: Optional[str] = Field(None, min_length=1, max_length=100, description="Action this permission allows")

class PermissionResponse(PermissionBase):
    """Schema for permission response."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PermissionWithRoles(PermissionResponse):
    """Schema for permission with roles."""
    roles: List[dict] = Field(default_factory=list)

class RolePermissionAssociation(BaseModel):
    """Schema for associating role with permission."""
    role_id: int
    permission_id: int