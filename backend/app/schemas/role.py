from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, validator
from datetime import datetime

class RoleBase(BaseModel):
    """Base schema for Role."""
    name: str = Field(..., min_length=1, max_length=100, description="Role name")
    description: Optional[str] = Field(None, max_length=255, description="Role description")
    is_system_role: bool = Field(False, description="Whether this is a system role")
    church_id: int = Field(..., description="Church ID")

class RoleCreate(RoleBase):
    """Schema for creating a role."""
    pass

class RoleUpdate(BaseModel):
    """Schema for updating a role."""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Role name")
    description: Optional[str] = Field(None, max_length=255, description="Role description")
    is_system_role: Optional[bool] = Field(None, description="Whether this is a system role")

class RoleResponse(RoleBase):
    """Schema for role response."""
    id: int
    created_at: datetime
    updated_at: datetime
    permissions: List[dict] = Field(default_factory=list)

    class Config:
        from_attributes = True

class RoleWithUsers(RoleResponse):
    """Schema for role with users."""
    users: List[dict] = Field(default_factory=list)

class RolePermissionUpdate(BaseModel):
    """Schema for updating role permissions."""
    permission_ids: List[int] = Field(..., description="List of permission IDs")

class UserRoleAssignment(BaseModel):
    """Schema for assigning user to role."""
    user_id: int
    role_id: int

class UserRoleRemove(BaseModel):
    """Schema for removing user from role."""
    user_id: int
    role_id: int