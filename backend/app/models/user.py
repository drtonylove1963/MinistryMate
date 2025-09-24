from sqlalchemy import Column, String, Boolean, DateTime, func, Integer, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum
from app.models.base import TenantModel

class UserRole(enum.Enum):
    """User roles enum."""
    SUPER_ADMIN = "super_admin"
    CHURCH_ADMIN = "church_admin"
    PASTOR = "pastor"
    MEMBER = "member"

class User(TenantModel):
    """User model for authentication and authorization."""
    __tablename__ = "user"

    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.MEMBER, nullable=False)
    last_login = Column(DateTime, nullable=True)
    church_id = Column(Integer, ForeignKey('church.id'), nullable=False)
    created_by = Column(Integer, ForeignKey('user.id'), nullable=True, name="user_created_by")

    # Relationships
    church = relationship("Church", back_populates="users", foreign_keys="User.church_id")
    roles = relationship("Role", secondary="user_role", back_populates="users")
    #created_users = relationship("User", remote_side=[BaseModel.id], foreign_keys=[created_by])
    member_profile = relationship("Member", back_populates="user", uselist=False)

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', first_name='{self.first_name}')>"

    def to_dict(self):
        """Convert user to dictionary."""
        return {
            "id": self.id,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "phone": self.phone,
            "is_active": self.is_active,
            "email_verified": self.email_verified,
            "role": self.role.value if self.role else None,
            "last_login": self.last_login,
            "church_id": self.church_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    def has_role(self, role_name: str) -> bool:
        """Check if user has a specific role."""
        return self.role.value == role_name

    def is_super_admin(self) -> bool:
        """Check if user is a super admin."""
        return self.role == UserRole.SUPER_ADMIN

    def is_church_admin(self) -> bool:
        """Check if user is a church admin."""
        return self.role == UserRole.CHURCH_ADMIN

    def is_pastor(self) -> bool:
        """Check if user is a pastor."""
        return self.role == UserRole.PASTOR

    def can_manage_church(self) -> bool:
        """Check if user can manage church."""
        return self.role in [UserRole.SUPER_ADMIN, UserRole.CHURCH_ADMIN]