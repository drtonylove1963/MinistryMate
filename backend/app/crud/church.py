from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.crud.base import CRUDBase
from app.models.church import Church
from app.schemas.church import ChurchCreate, ChurchUpdate
from app.core.security import get_password_hash

class CRUDChurch(CRUDBase[Church, ChurchCreate, ChurchUpdate]):
    """CRUD operations for Church model."""

    def get_by_subdomain(self, db: Session, subdomain: str) -> Optional[Church]:
        """Get church by subdomain."""
        return db.query(Church).filter(Church.subdomain == subdomain).first()

    def get_by_email(self, db: Session, email: str) -> Optional[Church]:
        """Get church by email."""
        return db.query(Church).filter(Church.email == email).first()

    def create(self, db: Session, *, obj_in: ChurchCreate) -> Church:
        """Create new church."""
        db_obj = Church(**obj_in.dict())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: Church,
        obj_in: ChurchUpdate
    ) -> Church:
        """Update church."""
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_active_churches(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Church]:
        """Get active churches."""
        return db.query(Church).filter(
            Church.is_active == True
        ).offset(skip).limit(limit).all()

    def get_churches_by_subscription(
        self,
        db: Session,
        subscription_status: str,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Church]:
        """Get churches by subscription status."""
        return db.query(Church).filter(
            Church.subscription_status == subscription_status
        ).offset(skip).limit(limit).all()

    def get_churches_with_member_count(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get churches with member count."""
        from sqlalchemy import func
        from app.models.member import Member, MemberStatus

        query = db.query(
            Church,
            func.count(Member.id).label('member_count')
        ).outerjoin(
            Member,
            and_(Member.church_id == Church.id, Member.status == MemberStatus.ACTIVE.value)
        ).group_by(Church.id)

        return query.offset(skip).limit(limit).all()

    def get_church_stats(self, db: Session, church_id: int) -> Dict[str, Any]:
        """Get church statistics."""
        from sqlalchemy import func
        from app.models.member import Member
        from app.models.user import User

        # Member statistics
        total_members = db.query(func.count(Member.id)).filter(
            Member.church_id == church_id
        ).scalar() or 0

        active_members = db.query(func.count(Member.id)).filter(
            and_(Member.church_id == church_id, Member.status == MemberStatus.ACTIVE.value)
        ).scalar() or 0

        baptized_members = db.query(func.count(Member.id)).filter(
            and_(Member.church_id == church_id, Member.is_baptized == True)
        ).scalar() or 0

        # User statistics
        total_users = db.query(func.count(User.id)).filter(
            User.church_id == church_id
        ).scalar() or 0

        active_users = db.query(func.count(User.id)).filter(
            and_(User.church_id == church_id, User.is_active == True)
        ).scalar() or 0

        return {
            "total_members": total_members,
            "active_members": active_members,
            "baptized_members": baptized_members,
            "total_users": total_users,
            "active_users": active_users
        }

    def search_churches(
        self,
        db: Session,
        search_term: str,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Church]:
        """Search churches by name or location."""
        return db.query(Church).filter(
            or_(
                Church.name.ilike(f"%{search_term}%"),
                Church.city.ilike(f"%{search_term}%"),
                Church.state.ilike(f"%{search_term}%"),
                Church.subdomain.ilike(f"%{search_term}%")
            )
        ).offset(skip).limit(limit).all()

    def get_churches_needing_attention(self, db: Session) -> List[Church]:
        """Get churches that need attention (trial ending, inactive, etc.)."""
        from datetime import datetime, timedelta

        # Churches with trial ending in next 7 days
        trial_end_cutoff = datetime.utcnow() + timedelta(days=7)

        return db.query(Church).filter(
            or_(
                and_(
                    Church.subscription_status == "trial",
                    Church.subscription_ends_at <= trial_end_cutoff
                ),
                and_(
                    Church.subscription_status == "active",
                    Church.subscription_ends_at <= datetime.utcnow()
                ),
                Church.is_active == False
            )
        ).all()

    def update_subscription_status(
        self,
        db: Session,
        church_id: int,
        status: str,
        ends_at: Optional[Any] = None
    ) -> Church:
        """Update church subscription status."""
        church = self.get(db, id=church_id, tenant_id=church_id)
        if church:
            church.subscription_status = status
            if ends_at:
                church.subscription_ends_at = ends_at
            db.add(church)
            db.commit()
            db.refresh(church)
        return church

    def validate_subdomain(self, db: Session, subdomain: str, exclude_id: Optional[int] = None) -> bool:
        """Validate if subdomain is available."""
        query = db.query(Church).filter(Church.subdomain == subdomain)
        if exclude_id:
            query = query.filter(Church.id != exclude_id)
        return query.first() is None

    def get_church_domains(self, db: Session) -> List[str]:
        """Get all church domains/subdomains."""
        result = db.query(Church.subdomain).filter(Church.is_active == True).all()
        return [row[0] for row in result]

    def bulk_update_status(
        self,
        db: Session,
        church_ids: List[int],
        is_active: bool
    ) -> List[Church]:
        """Bulk update church active status."""
        churches = db.query(Church).filter(Church.id.in_(church_ids)).all()
        for church in churches:
            church.is_active = is_active
            db.add(church)
        db.commit()
        return churches

    def get_church_with_settings(self, db: Session, church_id: int) -> Optional[Dict[str, Any]]:
        """Get church with parsed settings."""
        church = self.get(db, id=church_id, tenant_id=church_id)
        if not church:
            return None

        import json
        settings = {}
        if church.settings:
            try:
                settings = json.loads(church.settings)
            except json.JSONDecodeError:
                settings = {}

        return {
            "church": church,
            "settings": settings
        }

    def update_settings(
        self,
        db: Session,
        church_id: int,
        settings: Dict[str, Any]
    ) -> Church:
        """Update church settings."""
        import json
        church = self.get(db, id=church_id, tenant_id=church_id)
        if church:
            church.settings = json.dumps(settings)
            db.add(church)
            db.commit()
            db.refresh(church)
        return church

church = CRUDChurch(Church)