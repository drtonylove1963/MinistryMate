from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Enum, Text, Date, Boolean
from sqlalchemy.orm import relationship
import enum
from app.models.base import TenantModel

class MemberStatus(enum.Enum):
    """Member status enum."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    VISITOR = "visitor"
    BAPTIZED = "baptized"
    TRANSFERRED = "transferred"
    DECEASED = "deceased"

class Gender(enum.Enum):
    """Gender enum."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class Member(TenantModel):
    """Member model extending User with church-specific information."""
    __tablename__ = "member"

    user_id = Column(Integer, ForeignKey('user.id'), nullable=False, unique=True)
    church_id = Column(Integer, ForeignKey('church.id'), nullable=False)
    membership_date = Column(Date, nullable=True)
    baptism_date = Column(Date, nullable=True)
    status = Column(Enum(MemberStatus), default=MemberStatus.ACTIVE, nullable=False)
    gender = Column(Enum(Gender), nullable=True)
    birth_date = Column(Date, nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)
    country = Column(String(100), nullable=True)
    occupation = Column(String(100), nullable=True)
    marital_status = Column(String(50), nullable=True)
    spouse_name = Column(String(100), nullable=True)
    children_count = Column(Integer, default=0, nullable=True)
    emergency_contact_name = Column(String(100), nullable=True)
    emergency_contact_phone = Column(String(50), nullable=True)
    emergency_contact_relationship = Column(String(100), nullable=True)
    medical_notes = Column(Text, nullable=True)
    spiritual_notes = Column(Text, nullable=True)
    ministry_involvement = Column(Text, nullable=True)
    skills = Column(Text, nullable=True)
    interests = Column(Text, nullable=True)
    is_baptized = Column(Boolean, default=False, nullable=False)
    baptism_location = Column(String(255), nullable=True)
    baptism_minister = Column(String(100), nullable=True)
    previous_church = Column(String(255), nullable=True)
    transfer_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    profile_picture_url = Column(String(500), nullable=True)

    # Relationships
    user = relationship("User", back_populates="member_profile")
    church = relationship("Church", back_populates="members")
    #groups = relationship("GroupMember", back_populates="member")
    #attendance_records = relationship("Attendance", back_populates="member")
    #contributions = relationship("Contribution", back_populates="member")

    def __repr__(self):
        return f"<Member(id={self.id}, user_id={self.user_id}, status='{self.status}')>"

    def to_dict(self):
        """Convert member to dictionary."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "church_id": self.church_id,
            "membership_date": self.membership_date,
            "baptism_date": self.baptism_date,
            "status": self.status.value if self.status else None,
            "gender": self.gender.value if self.gender else None,
            "birth_date": self.birth_date,
            "address": self.address,
            "city": self.city,
            "state": self.state,
            "postal_code": self.postal_code,
            "country": self.country,
            "occupation": self.occupation,
            "marital_status": self.marital_status,
            "spouse_name": self.spouse_name,
            "children_count": self.children_count,
            "emergency_contact_name": self.emergency_contact_name,
            "emergency_contact_phone": self.emergency_contact_phone,
            "emergency_contact_relationship": self.emergency_contact_relationship,
            "medical_notes": self.medical_notes,
            "spiritual_notes": self.spiritual_notes,
            "ministry_involvement": self.ministry_involvement,
            "skills": self.skills,
            "interests": self.interests,
            "is_baptized": self.is_baptized,
            "baptism_location": self.baptism_location,
            "baptism_minister": self.baptism_minister,
            "previous_church": self.previous_church,
            "transfer_date": self.transfer_date,
            "notes": self.notes,
            "profile_picture_url": self.profile_picture_url,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    def get_full_name(self):
        """Get member's full name."""
        if self.user:
            return f"{self.user.first_name} {self.user.last_name}"
        return "Unknown"

    def is_active_member(self):
        """Check if member is active."""
        return self.status == MemberStatus.ACTIVE

    def get_age(self):
        """Calculate member's age."""
        if self.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.birth_date.year - ((today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        return None