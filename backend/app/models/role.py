from sqlalchemy import Column, String, Integer, ForeignKey, Table, Boolean
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

# Association table for many-to-many relationship between users and roles
user_role = Table(
    'user_role',
    BaseModel.metadata,
    Column('user_id', Integer, ForeignKey('user.id'), primary_key=True),
    Column('role_id', Integer, ForeignKey('role.id'), primary_key=True)
)

# Association table for many-to-many relationship between roles and permissions
role_permission = Table(
    'role_permission',
    BaseModel.metadata,
    Column('role_id', Integer, ForeignKey('role.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permission.id'), primary_key=True)
)

class Role(BaseModel):
    """Role model for RBAC system."""
    __tablename__ = "role"

    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255), nullable=True)
    is_system_role = Column(Boolean, default=False, nullable=False)
    church_id = Column(Integer, ForeignKey('church.id'), nullable=False)

    # Relationships
    users = relationship("User", secondary=user_role, back_populates="roles")
    permissions = relationship("Permission", secondary=role_permission, back_populates="roles")
    church = relationship("Church", back_populates="roles")

    def __repr__(self):
        return f"<Role(id={self.id}, name='{self.name}')>"

    def to_dict(self):
        """Convert role to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_system_role": self.is_system_role,
            "church_id": self.church_id,
            "permissions": [p.to_dict() for p in self.permissions],
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

class Permission(BaseModel):
    """Permission model for RBAC system."""
    __tablename__ = "permission"

    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255), nullable=True)
    resource = Column(String(100), nullable=False)
    action = Column(String(100), nullable=False)

    # Relationships
    roles = relationship("Role", secondary=role_permission, back_populates="permissions")

    def __repr__(self):
        return f"<Permission(id={self.id}, name='{self.name}', resource='{self.resource}', action='{self.action}')>"

    def to_dict(self):
        """Convert permission to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "resource": self.resource,
            "action": self.action,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }