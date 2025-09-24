from sqlalchemy import Column, String, Boolean, DateTime, func, Text, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class Church(BaseModel):
    """Church model representing a tenant."""
    __tablename__ = "church"

    name = Column(String(255), nullable=False, index=True)
    subdomain = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    website = Column(String(255), nullable=True)
    logo_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    subscription_status = Column(String(50), default="trial", nullable=False)
    subscription_ends_at = Column(DateTime, nullable=True)
    max_members = Column(Integer, default=100, nullable=False)
    settings = Column(Text, nullable=True)  # JSON settings
    created_by = Column(Integer, ForeignKey('user.id'), nullable=True, name="church_created_by")

    # Relationships
    users = relationship("User", back_populates="church", foreign_keys="User.church_id")
    members = relationship("Member", back_populates="church")
    roles = relationship("Role", back_populates="church")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self):
        return f"<Church(id={self.id}, name='{self.name}', subdomain='{self.subdomain}')>"

    def to_dict(self):
        """Convert church to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "subdomain": self.subdomain,
            "description": self.description,
            "address": self.address,
            "city": self.city,
            "state": self.state,
            "country": self.country,
            "postal_code": self.postal_code,
            "phone": self.phone,
            "email": self.email,
            "website": self.website,
            "logo_url": self.logo_url,
            "is_active": self.is_active,
            "subscription_status": self.subscription_status,
            "subscription_ends_at": self.subscription_ends_at,
            "max_members": self.max_members,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }