from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func

from app.crud.base import CRUDBase
from app.models.member import Member, MemberStatus, Gender
from app.schemas.member import MemberCreate, MemberUpdate
from app.models.user import User

class CRUDMember(CRUDBase[Member, MemberCreate, MemberUpdate]):
    """CRUD operations for Member model."""

    def get_by_user_id(self, db: Session, user_id: int, church_id: int) -> Optional[Member]:
        """Get member by user ID and church."""
        return db.query(Member).filter(
            and_(Member.user_id == user_id, Member.church_id == church_id)
        ).first()

    def create(self, db: Session, *, obj_in: MemberCreate) -> Member:
        """Create new member."""
        db_obj = Member(
            user_id=obj_in.user_id,
            church_id=obj_in.church_id,
            tenant_id=obj_in.church_id,  # Set tenant_id to church_id
            membership_date=obj_in.membership_date,
            baptism_date=obj_in.baptism_date,
            status=obj_in.status,
            gender=obj_in.gender,
            birth_date=obj_in.birth_date,
            address=obj_in.address,
            city=obj_in.city,
            state=obj_in.state,
            postal_code=obj_in.postal_code,
            country=obj_in.country,
            occupation=obj_in.occupation,
            marital_status=obj_in.marital_status,
            spouse_name=obj_in.spouse_name,
            children_count=obj_in.children_count,
            emergency_contact_name=obj_in.emergency_contact_name,
            emergency_contact_phone=obj_in.emergency_contact_phone,
            emergency_contact_relationship=obj_in.emergency_contact_relationship,
            medical_notes=obj_in.medical_notes,
            spiritual_notes=obj_in.spiritual_notes,
            ministry_involvement=obj_in.ministry_involvement,
            skills=obj_in.skills,
            interests=obj_in.interests,
            baptism_location=obj_in.baptism_location,
            baptism_minister=obj_in.baptism_minister,
            previous_church=obj_in.previous_church,
            transfer_date=obj_in.transfer_date,
            notes=obj_in.notes,
            profile_picture_url=obj_in.profile_picture_url
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_active_members(
        self,
        db: Session,
        church_id: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get active members."""
        return db.query(Member).filter(
            and_(Member.church_id == church_id, Member.status == MemberStatus.ACTIVE.value)
        ).offset(skip).limit(limit).all()

    def get_members_by_status(
        self,
        db: Session,
        status: MemberStatus,
        church_id: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get members by status."""
        return db.query(Member).filter(
            and_(Member.church_id == church_id, Member.status == status)
        ).offset(skip).limit(limit).all()

    def get_baptized_members(
        self,
        db: Session,
        church_id: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get baptized members."""
        return db.query(Member).filter(
            and_(Member.church_id == church_id, Member.is_baptized == True)
        ).offset(skip).limit(limit).all()

    def get_members_by_gender(
        self,
        db: Session,
        gender: Gender,
        church_id: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get members by gender."""
        return db.query(Member).filter(
            and_(Member.church_id == church_id, Member.gender == gender)
        ).offset(skip).limit(limit).all()

    def get_new_members(
        self,
        db: Session,
        church_id: int,
        days: int = 30,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get new members within specified days."""
        from datetime import datetime, timedelta

        cutoff_date = datetime.utcnow().date() - timedelta(days=days)
        return db.query(Member).filter(
            and_(
                Member.church_id == church_id,
                Member.membership_date >= cutoff_date
            )
        ).offset(skip).limit(limit).all()

    def search_members(
        self,
        db: Session,
        church_id: int,
        search_term: str,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Search members by name or other fields."""
        return db.query(Member).join(User).filter(
            and_(
                Member.church_id == church_id,
                or_(
                    User.first_name.ilike(f"%{search_term}%"),
                    User.last_name.ilike(f"%{search_term}%"),
                    User.email.ilike(f"%{search_term}%"),
                    Member.skills.ilike(f"%{search_term}%"),
                    Member.ministry_involvement.ilike(f"%{search_term}%"),
                    Member.interests.ilike(f"%{search_term}%")
                )
            )
        ).offset(skip).limit(limit).all()

    def get_member_stats(self, db: Session, church_id: int) -> Dict[str, Any]:
        """Get member statistics for a church."""
        # Total members
        total_members = db.query(func.count(Member.id)).filter(
            Member.church_id == church_id
        ).scalar() or 0

        # Active members
        active_members = db.query(func.count(Member.id)).filter(
            and_(Member.church_id == church_id, Member.status == MemberStatus.ACTIVE.value)
        ).scalar() or 0

        # Baptized members
        baptized_members = db.query(func.count(Member.id)).filter(
            and_(Member.church_id == church_id, Member.is_baptized == True)
        ).scalar() or 0

        # Members by status
        status_counts = {}
        for status in MemberStatus:
            count = db.query(func.count(Member.id)).filter(
                and_(Member.church_id == church_id, Member.status == status.value)
            ).scalar() or 0
            status_counts[status.value] = count

        # Members by gender
        gender_counts = {}
        for gender in Gender:
            count = db.query(func.count(Member.id)).filter(
                and_(Member.church_id == church_id, Member.gender == gender.value)
            ).scalar() or 0
            gender_counts[gender.value] = count

        # Count members with unknown gender
        unknown_count = db.query(func.count(Member.id)).filter(
            and_(Member.church_id == church_id, Member.gender.is_(None))
        ).scalar() or 0
        gender_counts['unknown'] = unknown_count

        # New members this month
        from datetime import datetime, date
        current_month = date.today().replace(day=1)
        new_members_this_month = db.query(func.count(Member.id)).filter(
            and_(
                Member.church_id == church_id,
                Member.membership_date >= current_month
            )
        ).scalar() or 0

        # Age demographics
        today = date.today()
        age_groups = {
            "0-17": 0,
            "18-25": 0,
            "26-35": 0,
            "36-50": 0,
            "51-65": 0,
            "65+": 0
        }

        members_with_age = db.query(Member).filter(
            and_(Member.church_id == church_id, Member.birth_date.isnot(None))
        ).all()

        for member in members_with_age:
            if member.birth_date:
                age = today.year - member.birth_date.year - ((today.month, today.day) < (member.birth_date.month, member.birth_date.day))
                if age <= 17:
                    age_groups["0-17"] += 1
                elif 18 <= age <= 25:
                    age_groups["18-25"] += 1
                elif 26 <= age <= 35:
                    age_groups["26-35"] += 1
                elif 36 <= age <= 50:
                    age_groups["36-50"] += 1
                elif 51 <= age <= 65:
                    age_groups["51-65"] += 1
                else:
                    age_groups["65+"] += 1

        return {
            "total_members": total_members,
            "active_members": active_members,
            "baptized_members": baptized_members,
            "new_members_this_month": new_members_this_month,
            "members_by_status": status_counts,
            "members_by_gender": gender_counts,
            "age_groups": age_groups
        }

    def get_upcoming_birthdays(
        self,
        db: Session,
        church_id: int,
        days: int = 30,
        *,
        limit: int = 50
    ) -> List[Member]:
        """Get members with birthdays in the next N days."""
        from datetime import date, timedelta

        today = date.today()
        end_date = today + timedelta(days=days)

        # Handle year boundary
        if today.month == 12 and today.day + days > 31:
            # Birthday search spans across year boundary
            query = db.query(Member).join(User).filter(
                and_(
                    Member.church_id == church_id,
                    Member.birth_date.isnot(None),
                    or_(
                        and_(
                            func.extract('month', Member.birth_date) == today.month,
                            func.extract('day', Member.birth_date) >= today.day
                        ),
                        and_(
                            func.extract('month', Member.birth_date) < today.month,
                            func.extract('day', Member.birth_date) <= end_date.day
                        )
                    )
                )
            )
        else:
            # Normal case within same year
            query = db.query(Member).join(User).filter(
                and_(
                    Member.church_id == church_id,
                    Member.birth_date.isnot(None),
                    func.extract('month', Member.birth_date) >= today.month,
                    func.extract('day', Member.birth_date) >= today.day,
                    func.extract('month', Member.birth_date) <= end_date.month,
                    func.extract('day', Member.birth_date) <= end_date.day
                )
            )

        return query.order_by(
            func.extract('month', Member.birth_date),
            func.extract('day', Member.birth_date)
        ).limit(limit).all()

    def get_members_by_ministry(
        self,
        db: Session,
        church_id: int,
        ministry: str,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get members involved in a specific ministry."""
        return db.query(Member).join(User).filter(
            and_(
                Member.church_id == church_id,
                Member.ministry_involvement.ilike(f"%{ministry}%")
            )
        ).offset(skip).limit(limit).all()

    def get_members_with_skills(
        self,
        db: Session,
        church_id: int,
        skills: List[str],
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get members with specific skills."""
        skill_conditions = []
        for skill in skills:
            skill_conditions.append(Member.skills.ilike(f"%{skill}%"))

        return db.query(Member).join(User).filter(
            and_(
                Member.church_id == church_id,
                or_(*skill_conditions)
            )
        ).offset(skip).limit(limit).all()

    def get_members_for_anniversary(
        self,
        db: Session,
        church_id: int,
        years: int,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[Member]:
        """Get members celebrating membership anniversary."""
        from datetime import date, timedelta

        cutoff_date = date.today() - timedelta(days=years * 365)
        return db.query(Member).join(User).filter(
            and_(
                Member.church_id == church_id,
                Member.membership_date <= cutoff_date,
                func.extract('month', Member.membership_date) == date.today().month,
                func.extract('day', Member.membership_date) == date.today().day
            )
        ).offset(skip).limit(limit).all()

    def bulk_update_status(
        self,
        db: Session,
        member_ids: List[int],
        church_id: int,
        status: MemberStatus
    ) -> List[Member]:
        """Bulk update member status."""
        members = db.query(Member).filter(
            and_(Member.id.in_(member_ids), Member.church_id == church_id)
        ).all()
        for member in members:
            member.status = status
            db.add(member)
        db.commit()
        return members

    def get_members_for_export(
        self,
        db: Session,
        church_id: int,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Member]:
        """Get members for export with filtering."""
        query = db.query(Member).join(User).filter(Member.church_id == church_id)

        # Apply filters
        if filters:
            if "status" in filters:
                query = query.filter(Member.status == filters["status"])
            if "gender" in filters:
                query = query.filter(Member.gender == filters["gender"])
            if "is_baptized" in filters:
                query = query.filter(Member.is_baptized == filters["is_baptized"])
            if "ministry_involvement" in filters:
                query = query.filter(
                    Member.ministry_involvement.ilike(f"%{filters['ministry_involvement']}%")
                )

        return query.all()

member = CRUDMember(Member)