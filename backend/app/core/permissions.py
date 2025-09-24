from typing import Optional, List, Dict, Any
from functools import wraps
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.core.security import get_current_user
from app.models.user import User, UserRole
from app.models.role import Role, Permission
from app.models.church import Church

# Permission definitions
PERMISSIONS = {
    # Church permissions
    "view_church": "View church information",
    "manage_church": "Manage church settings",
    "manage_subscription": "Manage church subscription",

    # User permissions
    "view_users": "View user list",
    "manage_users": "Manage users (create, update, delete)",
    "manage_user_roles": "Manage user roles and permissions",

    # Member permissions
    "view_members": "View member directory",
    "manage_members": "Manage members (create, update, delete)",
    "export_members": "Export member data",
    "view_member_sensitive": "View sensitive member information",

    # Group permissions
    "view_groups": "View groups",
    "manage_groups": "Manage groups",

    # Attendance permissions
    "view_attendance": "View attendance records",
    "manage_attendance": "Manage attendance",

    # Contribution permissions
    "view_contributions": "View contributions",
    "manage_contributions": "Manage contributions",

    # Communication permissions
    "send_communications": "Send communications",
    "manage_templates": "Manage communication templates",

    # System permissions
    "view_reports": "View reports",
    "manage_system": "Manage system settings",
    "backup_data": "Backup and restore data"
}

# Default role permissions
DEFAULT_ROLE_PERMISSIONS = {
    "super_admin": list(PERMISSIONS.keys()),
    "church_admin": [
        "view_church", "manage_church", "manage_subscription",
        "view_users", "manage_users", "manage_user_roles",
        "view_members", "manage_members", "export_members", "view_member_sensitive",
        "view_groups", "manage_groups",
        "view_attendance", "manage_attendance",
        "view_contributions", "manage_contributions",
        "send_communications", "manage_templates",
        "view_reports", "backup_data"
    ],
    "pastor": [
        "view_church",
        "view_users",
        "view_members", "manage_members", "view_member_sensitive",
        "view_groups", "manage_groups",
        "view_attendance", "manage_attendance",
        "view_contributions",
        "send_communications",
        "view_reports"
    ],
    "member": [
        "view_members"
    ]
}

class PermissionChecker:
    """Permission checking utility."""

    def __init__(self, required_permissions: List[str]):
        self.required_permissions = required_permissions

    def __call__(self, current_user: User = Depends(get_current_user)):
        """Check if user has required permissions."""
        if not self._has_permissions(current_user, self.required_permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required permissions: {', '.join(self.required_permissions)}"
            )
        return current_user

    def _has_permissions(self, user: User, permissions: List[str]) -> bool:
        """Check if user has specified permissions."""
        if user.role == UserRole.SUPER_ADMIN:
            return True

        # Check role-based permissions through database relationships
        user_permissions = set()

        # Get permissions from user's roles
        for role in user.roles:
            for permission in role.permissions:
                user_permissions.add(permission.name)

        # Also check fallback to default role permissions for backward compatibility
        if not user_permissions:
            user_role_permissions = DEFAULT_ROLE_PERMISSIONS.get(user.role.value, [])
            user_permissions.update(user_role_permissions)

        # Check if user has all required permissions
        for permission in permissions:
            if permission not in user_permissions:
                return False

        return True

def require_permissions(permissions: List[str]):
    """Decorator to require specific permissions."""
    return PermissionChecker(permissions)

# Permission dependencies
require_church_management = require_permissions(["manage_church"])
require_user_management = require_permissions(["manage_users"])
require_member_management = require_permissions(["manage_members"])
require_member_view = require_permissions(["view_members"])
require_sensitive_data = require_permissions(["view_member_sensitive"])
require_system_management = require_permissions(["manage_system"])

class RoleManager:
    """Role management utility."""

    @staticmethod
    def create_default_roles(db: Session, church: Church):
        """Create default roles for a new church."""
        # First create default permissions if they don't exist
        RoleManager.create_default_permissions(db)

        default_roles = [
            {
                "name": "Super Admin",
                "description": "Super administrator with full access",
                "is_system_role": True,
                "permissions": DEFAULT_ROLE_PERMISSIONS["super_admin"]
            },
            {
                "name": "Church Admin",
                "description": "Church administrator with management access",
                "is_system_role": True,
                "permissions": DEFAULT_ROLE_PERMISSIONS["church_admin"]
            },
            {
                "name": "Pastor",
                "description": "Pastor with limited management access",
                "is_system_role": True,
                "permissions": DEFAULT_ROLE_PERMISSIONS["pastor"]
            },
            {
                "name": "Member",
                "description": "Regular church member",
                "is_system_role": True,
                "permissions": DEFAULT_ROLE_PERMISSIONS["member"]
            }
        ]

        created_roles = []

        for role_data in default_roles:
            # Check if role already exists for this church
            existing_role = db.query(Role).filter(
                Role.name == role_data["name"],
                Role.church_id == church.id
            ).first()

            if not existing_role:
                role = Role(
                    name=role_data["name"],
                    description=role_data["description"],
                    is_system_role=role_data["is_system_role"],
                    church_id=church.id,
                    tenant_id=church.id
                )
                db.add(role)
                db.commit()
                db.refresh(role)

                # Assign permissions to role
                for permission_name in role_data["permissions"]:
                    permission = db.query(Permission).filter(Permission.name == permission_name).first()
                    if permission:
                        role.permissions.append(permission)

                db.commit()
                created_roles.append(role)
            else:
                created_roles.append(existing_role)

        return created_roles

    @staticmethod
    def create_default_permissions(db: Session):
        """Create default permissions."""
        for permission_name, description in PERMISSIONS.items():
            # Check if permission already exists
            existing_permission = db.query(Permission).filter(Permission.name == permission_name).first()
            if existing_permission:
                continue

            # Extract resource and action from permission name
            parts = permission_name.split('_')
            if len(parts) >= 2:
                action = parts[0]
                resource = '_'.join(parts[1:])
            else:
                action = "view"
                resource = permission_name

            permission = Permission(
                name=permission_name,
                description=description,
                resource=resource,
                action=action
                # No tenant_id for system permissions
            )
            db.add(permission)

        db.commit()

    @staticmethod
    def get_user_permissions(db: Session, user: User) -> List[str]:
        """Get list of permissions for a user."""
        if user.role == UserRole.SUPER_ADMIN:
            return list(PERMISSIONS.keys())

        # Get permissions from user's roles in the database
        user_permissions = set()

        # Refresh user from database to get latest roles and permissions
        db.refresh(user)

        # Get permissions from user's roles
        for role in user.roles:
            for permission in role.permissions:
                user_permissions.add(permission.name)

        # Fallback to default permissions if no database permissions found
        if not user_permissions:
            user_permissions.update(DEFAULT_ROLE_PERMISSIONS.get(user.role.value, []))

        return list(user_permissions)

    @staticmethod
    def check_user_permission(db: Session, user: User, permission: str) -> bool:
        """Check if user has specific permission."""
        user_permissions = RoleManager.get_user_permissions(db, user)
        return permission in user_permissions

def tenant_ownership_required(resource_type: str):
    """Decorator to ensure user owns the resource or has appropriate permissions."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # This would be implemented based on specific resource types
            # For now, return the function as-is
            return await func(*args, **kwargs)
        return wrapper
    return decorator

# Common permission combinations
CHURCH_READ_PERMISSIONS = ["view_church"]
CHURCH_WRITE_PERMISSIONS = ["manage_church"]
USER_READ_PERMISSIONS = ["view_users"]
USER_WRITE_PERMISSIONS = ["manage_users", "manage_user_roles"]
MEMBER_READ_PERMISSIONS = ["view_members"]
MEMBER_WRITE_PERMISSIONS = ["manage_members"]
MEMBER_SENSITIVE_PERMISSIONS = ["view_member_sensitive"]
SYSTEM_READ_PERMISSIONS = ["view_reports"]
SYSTEM_WRITE_PERMISSIONS = ["manage_system", "backup_data"]