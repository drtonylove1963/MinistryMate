from datetime import datetime, timedelta
from typing import Optional, Union, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.config import settings
from app.database.base import get_db
from app.models.user import User, UserRole

# Password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT Security
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Generate password hash."""
    return pwd_context.hash(password)

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create JWT refresh token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
    """Verify JWT token and return payload."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != token_type:
            return None

        user_id: int = payload.get("user_id")
        email: str = payload.get("email")
        church_id: int = payload.get("church_id")
        role: str = payload.get("role")

        if user_id is None or email is None:
            return None

        return {
            "user_id": user_id,
            "email": email,
            "church_id": church_id,
            "role": role
        }
    except JWTError:
        return None

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user."""
    token = credentials.credentials
    token_data = verify_token(token)

    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == token_data["user_id"]).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user."""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def get_current_church_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current user with valid church."""
    if not current_user.church_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not associated with any church"
        )
    return current_user

def require_role(required_role: UserRole):
    """Decorator to require specific user role."""
    async def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {required_role.value} role"
            )
        return current_user
    return role_checker

def require_minimum_role(minimum_role: UserRole):
    """Decorator to require minimum user role."""
    role_hierarchy = {
        UserRole.MEMBER: 0,
        UserRole.PASTOR: 1,
        UserRole.CHURCH_ADMIN: 2,
        UserRole.SUPER_ADMIN: 3
    }

    async def role_checker(current_user: User = Depends(get_current_user)):
        user_role_level = role_hierarchy.get(current_user.role, 0)
        required_role_level = role_hierarchy.get(minimum_role, 0)

        if user_role_level < required_role_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires minimum {minimum_role.value} role"
            )
        return current_user
    return role_checker

# Role dependencies
require_super_admin = require_role(UserRole.SUPER_ADMIN)
require_church_admin = require_role(UserRole.CHURCH_ADMIN)
require_pastor = require_role(UserRole.PASTOR)
require_member = require_role(UserRole.MEMBER)

# Minimum role dependencies
require_minimum_church_admin = require_minimum_role(UserRole.CHURCH_ADMIN)
require_minimum_pastor = require_minimum_role(UserRole.PASTOR)

class TokenManager:
    """Token management utility."""

    @staticmethod
    def generate_token_pair(user: User) -> Dict[str, str]:
        """Generate access and refresh token pair."""
        access_token_data = {
            "user_id": user.id,
            "email": user.email,
            "church_id": user.church_id,
            "role": user.role.value
        }

        refresh_token_data = {
            "user_id": user.id,
            "email": user.email,
            "church_id": user.church_id,
            "role": user.role.value
        }

        access_token = create_access_token(access_token_data)
        refresh_token = create_refresh_token(refresh_token_data)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }

    @staticmethod
    def refresh_access_token(refresh_token: str) -> Optional[str]:
        """Refresh access token using refresh token."""
        token_data = verify_token(refresh_token, "refresh")
        if token_data is None:
            return None

        # Create new access token
        access_token_data = {
            "user_id": token_data["user_id"],
            "email": token_data["email"],
            "church_id": token_data.get("church_id"),
            "role": token_data.get("role")
        }

        return create_access_token(access_token_data)