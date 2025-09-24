from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.crud.base import CRUDBase
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    """CRUD operations for User model."""

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        """Get user by email."""
        return db.query(User).filter(User.email == email).first()

    def get_by_email_and_church(self, db: Session, email: str, church_id: int) -> Optional[User]:
        """Get user by email and church."""
        return db.query(User).filter(
            and_(User.email == email, User.church_id == church_id)
        ).first()

    def create(self, db: Session, *, obj_in: UserCreate) -> User:
        """Create new user with hashed password."""
        db_obj = User(
            email=obj_in.email,
            hashed_password=get_password_hash(obj_in.password),
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            phone=obj_in.phone,
            role=obj_in.role,
            church_id=obj_in.church_id,
            tenant_id=obj_in.church_id  # Set tenant_id to church_id
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: User,
        obj_in: UserUpdate
    ) -> User:
        """Update user."""
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)

        # Handle password update separately
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(update_data["password"])
            del update_data["password"]

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def authenticate(self, db: Session, *, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        user = self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def authenticate_with_church(self, db: Session, *, email: str, password: str, church_id: int) -> Optional[User]:
        """Authenticate user with email, password, and church ID."""
        user = self.get_by_email_and_church(db, email=email, church_id=church_id)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def update_password(self, db: Session, *, user_id: int, new_password: str) -> User:
        """Update user password."""
        user = self.get(db, id=user_id, tenant_id=user.church_id)
        if user:
            user.hashed_password = get_password_hash(new_password)
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    def get_active_users_by_church(
        self,
        db: Session,
        church_id: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Get active users by church."""
        return db.query(User).filter(
            and_(User.church_id == church_id, User.is_active == True)
        ).offset(skip).limit(limit).all()

    def get_users_by_role(
        self,
        db: Session,
        role: UserRole,
        church_id: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Get users by role and church."""
        return db.query(User).filter(
            and_(User.role == role, User.church_id == church_id)
        ).offset(skip).limit(limit).all()

    def search_users(
        self,
        db: Session,
        church_id: int,
        search_term: str,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Search users by name or email."""
        return db.query(User).filter(
            and_(
                User.church_id == church_id,
                or_(
                    User.first_name.ilike(f"%{search_term}%"),
                    User.last_name.ilike(f"%{search_term}%"),
                    User.email.ilike(f"%{search_term}%")
                )
            )
        ).offset(skip).limit(limit).all()

    def get_users_needing_verification(
        self,
        db: Session,
        church_id: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Get users who need email verification."""
        return db.query(User).filter(
            and_(
                User.church_id == church_id,
                User.email_verified == False,
                User.is_active == True
            )
        ).offset(skip).limit(limit).all()

    def bulk_update_status(
        self,
        db: Session,
        user_ids: List[int],
        church_id: int,
        is_active: bool
    ) -> List[User]:
        """Bulk update user active status."""
        users = db.query(User).filter(
            and_(User.id.in_(user_ids), User.church_id == church_id)
        ).all()
        for user in users:
            user.is_active = is_active
            db.add(user)
        db.commit()
        return users

    def bulk_update_role(
        self,
        db: Session,
        user_ids: List[int],
        church_id: int,
        role: UserRole
    ) -> List[User]:
        """Bulk update user role."""
        users = db.query(User).filter(
            and_(User.id.in_(user_ids), User.church_id == church_id)
        ).all()
        for user in users:
            user.role = role
            db.add(user)
        db.commit()
        return users

    def get_user_stats(self, db: Session, church_id: int) -> Dict[str, Any]:
        """Get user statistics for a church."""
        from sqlalchemy import func

        total_users = db.query(func.count(User.id)).filter(
            User.church_id == church_id
        ).scalar() or 0

        active_users = db.query(func.count(User.id)).filter(
            and_(User.church_id == church_id, User.is_active == True)
        ).scalar() or 0

        verified_users = db.query(func.count(User.id)).filter(
            and_(User.church_id == church_id, User.email_verified == True)
        ).scalar() or 0

        # Count by role
        role_counts = {}
        for role in UserRole:
            count = db.query(func.count(User.id)).filter(
                and_(User.church_id == church_id, User.role == role)
            ).scalar() or 0
            role_counts[role.value] = count

        return {
            "total_users": total_users,
            "active_users": active_users,
            "verified_users": verified_users,
            "role_counts": role_counts
        }

    def validate_email_unique(
        self,
        db: Session,
        email: str,
        church_id: int,
        exclude_id: Optional[int] = None
    ) -> bool:
        """Validate if email is unique within a church."""
        query = db.query(User).filter(
            and_(User.email == email, User.church_id == church_id)
        )
        if exclude_id:
            query = query.filter(User.id != exclude_id)
        return query.first() is None

    def get_users_by_last_login(
        self,
        db: Session,
        church_id: int,
        days: int = 30,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Get users who haven't logged in for specified days."""
        from datetime import datetime, timedelta

        cutoff_date = datetime.utcnow() - timedelta(days=days)
        return db.query(User).filter(
            and_(
                User.church_id == church_id,
                or_(User.last_login.is_(None), User.last_login <= cutoff_date),
                User.is_active == True
            )
        ).offset(skip).limit(limit).all()

    def update_last_login(self, db: Session, user_id: int) -> User:
        """Update user's last login timestamp."""
        from datetime import datetime
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.last_login = datetime.utcnow()
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    def get_users_for_export(
        self,
        db: Session,
        church_id: int,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[User]:
        """Get users for export with filtering."""
        query = db.query(User).filter(User.church_id == church_id)

        # Apply filters
        if filters:
            if "is_active" in filters:
                query = query.filter(User.is_active == filters["is_active"])
            if "role" in filters:
                query = query.filter(User.role == filters["role"])
            if "email_verified" in filters:
                query = query.filter(User.email_verified == filters["email_verified"])

        return query.all()

    def create_church_admin(
        self,
        db: Session,
        *,
        church_id: int,
        email: str,
        password: str,
        first_name: str,
        last_name: str
    ) -> User:
        """Create a church admin user."""
        return self.create(
            db,
            obj_in=UserCreate(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role=UserRole.CHURCH_ADMIN,
                church_id=church_id
            )
        )

user = CRUDUser(User)