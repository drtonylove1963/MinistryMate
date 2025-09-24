from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.crud.base import CRUDBase
from app.models.role import Role, Permission
from app.schemas.role import RoleCreate, RoleUpdate
from app.schemas.permission import PermissionCreate, PermissionUpdate

class CRUDRole(CRUDBase[Role, RoleCreate, RoleUpdate]):
    """CRUD operations for Role model."""

    def get_by_name_and_church(self, db: Session, *, name: str, church_id: int) -> Optional[Role]:
        """Get role by name and church."""
        return db.query(Role).filter(
            and_(Role.name == name, Role.church_id == church_id)
        ).first()

    def get_by_church(self, db: Session, church_id: int, *, skip: int = 0, limit: int = 100) -> List[Role]:
        """Get roles by church."""
        return db.query(Role).filter(
            Role.church_id == church_id
        ).offset(skip).limit(limit).all()

    def get_system_roles(self, db: Session, church_id: int) -> List[Role]:
        """Get system roles for a church."""
        return db.query(Role).filter(
            and_(Role.church_id == church_id, Role.is_system_role == True)
        ).all()

    def create_with_permissions(self, db: Session, *, obj_in: RoleCreate, permission_ids: List[int] = None) -> Role:
        """Create role with optional permissions."""
        db_obj = Role(
            name=obj_in.name,
            description=obj_in.description,
            is_system_role=obj_in.is_system_role,
            church_id=obj_in.church_id,
            tenant_id=obj_in.church_id
        )

        if permission_ids:
            permissions = db.query(Permission).filter(Permission.id.in_(permission_ids)).all()
            db_obj.permissions = permissions

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update_with_permissions(self, db: Session, *, db_obj: Role, obj_in: RoleUpdate, permission_ids: List[int] = None) -> Role:
        """Update role and its permissions."""
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        if permission_ids is not None:
            permissions = db.query(Permission).filter(Permission.id.in_(permission_ids)).all()
            db_obj.permissions = permissions

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_users_with_role(self, db: Session, role_id: int, church_id: int) -> List[Any]:
        """Get users with a specific role."""
        role = db.query(Role).filter(
            and_(Role.id == role_id, Role.church_id == church_id)
        ).first()

        if not role:
            return []

        return [user.to_dict() for user in role.users]

    def add_permission_to_role(self, db: Session, role_id: int, permission_id: int, church_id: int) -> Role:
        """Add permission to role."""
        role = db.query(Role).filter(
            and_(Role.id == role_id, Role.church_id == church_id)
        ).first()

        if not role:
            raise ValueError("Role not found")

        permission = db.query(Permission).filter(Permission.id == permission_id).first()
        if not permission:
            raise ValueError("Permission not found")

        if permission not in role.permissions:
            role.permissions.append(permission)
            db.commit()
            db.refresh(role)

        return role

    def remove_permission_from_role(self, db: Session, role_id: int, permission_id: int, church_id: int) -> Role:
        """Remove permission from role."""
        role = db.query(Role).filter(
            and_(Role.id == role_id, Role.church_id == church_id)
        ).first()

        if not role:
            raise ValueError("Role not found")

        permission = db.query(Permission).filter(Permission.id == permission_id).first()
        if not permission:
            raise ValueError("Permission not found")

        if permission in role.permissions:
            role.permissions.remove(permission)
            db.commit()
            db.refresh(role)

        return role

class CRUDPermission(CRUDBase[Permission, PermissionCreate, PermissionUpdate]):
    """CRUD operations for Permission model."""

    def get_by_name(self, db: Session, *, name: str) -> Optional[Permission]:
        """Get permission by name."""
        return db.query(Permission).filter(Permission.name == name).first()

    def get_by_resource(self, db: Session, resource: str, *, skip: int = 0, limit: int = 100) -> List[Permission]:
        """Get permissions by resource."""
        return db.query(Permission).filter(
            Permission.resource == resource
        ).offset(skip).limit(limit).all()

    def get_by_action(self, db: Session, action: str, *, skip: int = 0, limit: int = 100) -> List[Permission]:
        """Get permissions by action."""
        return db.query(Permission).filter(
            Permission.action == action
        ).offset(skip).limit(limit).all()

    def get_all_permissions(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[Permission]:
        """Get all permissions."""
        return db.query(Permission).offset(skip).limit(limit).all()

    def search_permissions(self, db: Session, search_term: str, *, skip: int = 0, limit: int = 100) -> List[Permission]:
        """Search permissions by name, description, or resource."""
        return db.query(Permission).filter(
            or_(
                Permission.name.ilike(f"%{search_term}%"),
                Permission.description.ilike(f"%{search_term}%"),
                Permission.resource.ilike(f"%{search_term}%"),
                Permission.action.ilike(f"%{search_term}%")
            )
        ).offset(skip).limit(limit).all()

    def get_roles_with_permission(self, db: Session, permission_id: int) -> List[Role]:
        """Get roles that have a specific permission."""
        permission = db.query(Permission).filter(Permission.id == permission_id).first()
        if not permission:
            return []

        return permission.roles

    def create_permission(self, db: Session, *, obj_in: PermissionCreate) -> Permission:
        """Create permission."""
        db_obj = Permission(
            name=obj_in.name,
            description=obj_in.description,
            resource=obj_in.resource,
            action=obj_in.action,
            tenant_id=1  # System-level permissions
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

crud_role = CRUDRole(Role)
crud_permission = CRUDPermission(Permission)