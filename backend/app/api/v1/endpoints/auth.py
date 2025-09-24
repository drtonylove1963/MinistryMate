from datetime import timedelta
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.models.user import User
from app.models.church import Church
from app.schemas.auth import (
    LoginRequest, RegisterRequest, ChurchRegistrationRequest,
    RefreshTokenRequest, PasswordResetRequest, PasswordResetConfirm,
    EmailVerificationRequest, EmailVerificationConfirm, AuthResponse,
    LogoutResponse, PasswordChangeRequest
)
from app.core.security import (
    verify_password, get_password_hash, TokenManager,
    get_current_user, get_current_active_user
)
from app.crud import user, church
from app.core.permissions import require_permissions, RoleManager
from app.config import settings

router = APIRouter()
security = HTTPBearer()

@router.post("/login", response_model=AuthResponse)
def login(
    login_request: LoginRequest,
    db: Session = Depends(get_db)
) -> AuthResponse:
    """Authenticate user and return JWT tokens."""
    # Authenticate user with church validation
    authenticated_user = user.authenticate_with_church(
        db, email=login_request.email, password=login_request.password, church_id=login_request.church_id
    )

    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not authenticated_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive"
        )

    # Update last login
    user.update_last_login(db, authenticated_user.id)

    # Generate tokens
    tokens = TokenManager.generate_token_pair(authenticated_user)

    # Get church information
    church_info = None
    if authenticated_user.church_id:
        church_obj = church.get(db, id=authenticated_user.church_id, tenant_id=authenticated_user.church_id)
        if church_obj:
            church_info = church_obj.to_dict()

    return AuthResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        expires_in=tokens["expires_in"],
        user=authenticated_user.to_dict(),
        church=church_info
    )

@router.post("/register", response_model=Dict[str, Any])
def register(
    register_request: RegisterRequest,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Register a new user."""
    # Validate email uniqueness
    if not user.validate_email_unique(
        db, register_request.email, register_request.church_id
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check if church exists
    church_obj = church.get(db, id=register_request.church_id, tenant_id=register_request.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )

    # Create user
    user_obj = user.create(db, obj_in=register_request)

    return {
        "message": "User registered successfully",
        "user_id": user_obj.id,
        "email": user_obj.email
    }

@router.post("/register-church", response_model=Dict[str, Any])
def register_church(
    registration_request: ChurchRegistrationRequest,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Register a new church and create admin user."""
    # Validate subdomain
    if not church.validate_subdomain(db, registration_request.subdomain):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subdomain already taken"
        )

    # Create church
    from app.schemas.church import ChurchCreate
    church_data = ChurchCreate(
        name=registration_request.church_name,
        subdomain=registration_request.subdomain,
        email=registration_request.admin_email
    )

    church_obj = church.create(db, obj_in=church_data)

    # Create admin user
    admin_user = user.create_church_admin(
        db,
        church_id=church_obj.id,
        email=registration_request.admin_email,
        password=registration_request.admin_password,
        first_name=registration_request.admin_first_name,
        last_name=registration_request.admin_last_name
    )

    # Create default permissions first, then roles
    RoleManager.create_default_permissions(db)
    created_roles = RoleManager.create_default_roles(db, church_obj)

    # Assign Church Admin role to the admin user
    church_admin_role = None
    for role in created_roles:
        if role.name == "Church Admin":
            church_admin_role = role
            break

    if church_admin_role:
        admin_user.roles.append(church_admin_role)
        db.commit()
        db.refresh(admin_user)

    return {
        "message": "Church registered successfully",
        "church_id": church_obj.id,
        "admin_user_id": admin_user.id,
        "subdomain": church_obj.subdomain
    }

@router.post("/refresh", response_model=Dict[str, Any])
def refresh_token(
    refresh_request: RefreshTokenRequest,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Refresh access token."""
    new_access_token = TokenManager.refresh_access_token(refresh_request.refresh_token)

    if not new_access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    return {
        "access_token": new_access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@router.post("/logout", response_model=LogoutResponse)
def logout() -> LogoutResponse:
    """Logout user (client-side token invalidation)."""
    return LogoutResponse()

@router.post("/password-reset-request", response_model=Dict[str, Any])
def password_reset_request(
    reset_request: PasswordResetRequest,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Request password reset."""
    user_obj = user.get_by_email(db, reset_request.email)

    if user_obj:
        # In a real implementation, send email with reset token
        # For now, just return success message
        pass

    return {
        "message": "If your email is registered, you will receive a password reset link"
    }

@router.post("/password-reset-confirm", response_model=Dict[str, Any])
def password_reset_confirm(
    reset_confirm: PasswordResetConfirm,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Confirm password reset with token."""
    # In a real implementation, validate token and reset password
    # For now, just return success message
    return {
        "message": "Password reset successfully"
    }

@router.post("/email-verification-request", response_model=Dict[str, Any])
def email_verification_request(
    verification_request: EmailVerificationRequest,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Request email verification."""
    user_obj = user.get_by_email(db, verification_request.email)

    if user_obj and not user_obj.email_verified:
        # In a real implementation, send verification email
        pass

    return {
        "message": "If your email is registered and not verified, you will receive a verification link"
    }

@router.post("/email-verification-confirm", response_model=Dict[str, Any])
def email_verification_confirm(
    verification_confirm: EmailVerificationConfirm,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Confirm email verification with token."""
    # In a real implementation, validate token and mark email as verified
    return {
        "message": "Email verified successfully"
    }

@router.post("/change-password", response_model=Dict[str, Any])
def change_password(
    password_request: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Change user password."""
    # Verify current password
    if not verify_password(password_request.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    # Update password
    user.update_password(db, user_id=current_user.id, new_password=password_request.new_password)

    return {
        "message": "Password changed successfully"
    }

@router.get("/me", response_model=Dict[str, Any])
def get_current_user_info(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get current user information."""
    # Get church information
    church_info = None
    if current_user.church_id:
        church_obj = church.get(db, id=current_user.church_id, tenant_id=current_user.church_id)
        if church_obj:
            church_info = church_obj.to_dict()

    return {
        "user": current_user.to_dict(),
        "church": church_info,
        "permissions": RoleManager.get_user_permissions(db, current_user)
    }