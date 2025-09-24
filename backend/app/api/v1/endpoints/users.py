from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.models.user import User, UserRole
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserList,
    UserPasswordUpdate, UserSummary
)
from app.core.security import (
    get_current_active_user, get_current_church_user,
    require_minimum_church_admin, require_minimum_pastor
)
from app.crud import user
from app.core.permissions import require_user_management

router = APIRouter()

@router.post("/", response_model=UserResponse)
def create_user(
    user_in: UserCreate,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> UserResponse:
    """Create a new user."""
    # Validate email uniqueness
    if not user.validate_email_unique(
        db, user_in.email, user_in.church_id
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered in this church"
        )

    # Check if user has permission to create users with the specified role
    if user_in.role == UserRole.SUPER_ADMIN and not current_user.is_super_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot create super admin users"
        )

    user_obj = user.create(db, obj_in=user_in)
    return user_obj

@router.get("/", response_model=UserList)
def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name or email"),
    role: Optional[UserRole] = Query(None, description="Filter by role"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> UserList:
    """Get list of users."""
    filters = {}
    if role:
        filters["role"] = role
    if is_active is not None:
        filters["is_active"] = is_active

    if search:
        users_list = user.search_users(
            db, current_user.church_id, search_term=search, skip=skip, limit=limit
        )
    else:
        users_list = user.get_multi(
            db, tenant_id=current_user.church_id, skip=skip, limit=limit, filters=filters
        )

    total = user.count(db, tenant_id=current_user.church_id, filters=filters)
    pages = (total + limit - 1) // limit

    return UserList(
        users=users_list,
        total=total,
        page=skip // limit + 1,
        size=limit,
        pages=pages
    )

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> UserResponse:
    """Get user by ID."""
    user_obj = user.get(db, id=user_id, tenant_id=current_user.church_id)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Users can only view their own profile unless they have appropriate permissions
    if (user_id != current_user.id and
        not current_user.can_manage_church() and
        not current_user.is_pastor()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this user"
        )

    return user_obj

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_in: UserUpdate,
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> UserResponse:
    """Update user information."""
    user_obj = user.get(db, id=user_id, tenant_id=current_user.church_id)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Users can only update their own profile unless they have appropriate permissions
    if (user_id != current_user.id and
        not current_user.can_manage_church()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this user"
        )

    # Regular users cannot change their role
    if (user_id == current_user.id and
        user_in.role and
        user_in.role != current_user.role):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot change your own role"
        )

    # Only super admins can create super admin users
    if (user_in.role == UserRole.SUPER_ADMIN and
        not current_user.is_super_admin()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot assign super admin role"
        )

    updated_user = user.update(db, db_obj=user_obj, obj_in=user_in)
    return updated_user

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Delete user."""
    user_obj = user.get(db, id=user_id, tenant_id=current_user.church_id)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Cannot delete yourself
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )

    # Cannot delete super admin unless you are super admin
    if (user_obj.is_super_admin() and
        not current_user.is_super_admin()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete super admin users"
        )

    user.remove(db, id=user_id, tenant_id=current_user.church_id)
    return {"message": "User deleted successfully"}

@router.post("/{user_id}/change-password", response_model=Dict[str, Any])
def change_user_password(
    user_id: int,
    password_update: UserPasswordUpdate,
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Change user password."""
    user_obj = user.get(db, id=user_id, tenant_id=current_user.church_id)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Users can only change their own password unless they have appropriate permissions
    if (user_id != current_user.id and
        not current_user.can_manage_church()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to change this user's password"
        )

    # Verify current password if changing own password
    if user_id == current_user.id:
        from app.core.security import verify_password
        if not verify_password(password_update.current_password, current_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )

    user.update_password(db, user_id=user_id, new_password=password_update.new_password)
    return {"message": "Password changed successfully"}

@router.post("/{user_id}/activate", response_model=Dict[str, Any])
def activate_user(
    user_id: int,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Activate user."""
    user_obj = user.get(db, id=user_id, tenant_id=current_user.church_id)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    user.update(db, db_obj=user_obj, obj_in={"is_active": True})
    return {"message": "User activated successfully"}

@router.post("/{user_id}/deactivate", response_model=Dict[str, Any])
def deactivate_user(
    user_id: int,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Deactivate user."""
    user_obj = user.get(db, id=user_id, tenant_id=current_user.church_id)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Cannot deactivate yourself
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )

    user.update(db, db_obj=user_obj, obj_in={"is_active": False})
    return {"message": "User deactivated successfully"}

@router.get("/role/{role}/users", response_model=List[UserSummary])
def get_users_by_role(
    role: UserRole,
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[UserSummary]:
    """Get users by role."""
    users_list = user.get_users_by_role(db, role, current_user.church_id)
    return users_list

@router.get("/stats/summary", response_model=Dict[str, Any])
def get_user_stats(
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get user statistics."""
    stats = user.get_user_stats(db, current_user.church_id)
    return stats

@router.post("/bulk/activate", response_model=Dict[str, Any])
def bulk_activate_users(
    user_ids: List[int],
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Bulk activate users."""
    updated_users = user.bulk_update_status(
        db, user_ids, current_user.church_id, True
    )
    return {
        "message": f"Activated {len(updated_users)} users",
        "activated_count": len(updated_users)
    }

@router.post("/bulk/deactivate", response_model=Dict[str, Any])
def bulk_deactivate_users(
    user_ids: List[int],
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Bulk deactivate users."""
    updated_users = user.bulk_update_status(
        db, user_ids, current_user.church_id, False
    )
    return {
        "message": f"Deactivated {len(updated_users)} users",
        "deactivated_count": len(updated_users)
    }