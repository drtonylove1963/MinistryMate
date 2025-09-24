from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, Text, ForeignKey, Date, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.base import TenantModel

class DonorPreferences(TenantModel):
    """Donor preferences model for tracking donor communication preferences."""
    __tablename__ = "donor_preferences"

    user_id = Column(Integer, ForeignKey('user.id'), nullable=False, unique=True)

    # Communication preferences
    email_receipts = Column(Boolean, default=True)
    email_updates = Column(Boolean, default=True)
    email_newsletter = Column(Boolean, default=False)
    sms_notifications = Column(Boolean, default=False)
    sms_marketing = Column(Boolean, default=False)

    # Privacy preferences
    anonymous_giving = Column(Boolean, default=False)
    public_recognition = Column(Boolean, default=True)
    tax_receipt_opt_in = Column(Boolean, default=True)

    # Communication frequency
    communication_frequency = Column(String(20), default="monthly")  # weekly, monthly, quarterly, never

    # Preferred channels
    preferred_communication = Column(String(20), default="email")  # email, sms, both

    # Additional preferences
    preferred_categories = Column(JSON)  # List of preferred donation category IDs
    notification_threshold = Column(Numeric(10, 2))  # Minimum donation amount for notifications

    # Metadata
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship (defined in app.models.relationships)
    user = relationship("User", back_populates="donor_preferences")

    def __repr__(self):
        return f"<DonorPreferences for User {self.user_id}>"

class DonorTaxInformation(TenantModel):
    """Donor tax information for tax receipt generation."""
    __tablename__ = "donor_tax_information"

    user_id = Column(Integer, ForeignKey('user.id'), nullable=False, unique=True)

    # Tax identification
    tax_id = Column(String(50))  # SSN, SIN, or other tax ID
    tax_country = Column(String(2), default="US")  # ISO country code

    # Address for tax purposes
    address_line1 = Column(String(200))
    address_line2 = Column(String(200))
    city = Column(String(100))
    state_province = Column(String(100))
    postal_code = Column(String(20))
    country = Column(String(2), default="US")

    # Tax receipt preferences
    receipt_type = Column(String(20), default="electronic")  # electronic, paper, both
    receipt_frequency = Column(String(20), default="individual")  # individual, annual

    # Tax year settings
    tax_year_end = Column(String(10), default="12-31")  # MM-DD format
    requires_annual_summary = Column(Boolean, default=True)

    # Legal information
    business_name = Column(String(200))  # For business donations
    business_tax_id = Column(String(50))  # EIN or equivalent
    is_business_account = Column(Boolean, default=False)

    # Metadata
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    verified = Column(Boolean, default=False)

    # Relationship (defined in app.models.relationships)
    user = relationship("User", back_populates="donor_tax_info")

    def __repr__(self):
        return f"<DonorTaxInformation for User {self.user_id}>"

class DonorProfile(TenantModel):
    """Extended donor profile with giving history and analytics."""
    __tablename__ = "donor_profile"

    user_id = Column(Integer, ForeignKey('user.id'), nullable=False, unique=True)

    # Giving summary
    total_donations = Column(Numeric(10, 2), default=0.0)
    tax_deductible_amount = Column(Numeric(10, 2), default=0.0)
    donation_count = Column(Integer, default=0)
    first_donation_date = Column(DateTime)
    last_donation_date = Column(DateTime)

    # Giving patterns
    average_donation = Column(Numeric(10, 2), default=0.0)
    largest_donation = Column(Numeric(10, 2), default=0.0)
    preferred_donation_type = Column(String(20))  # one_time, recurring, pledge
    preferred_category = Column(String(100))  # Most donated category name

    # Recurring giving
    has_recurring_donations = Column(Boolean, default=False)
    active_recurring_count = Column(Integer, default=0)
    total_recurring_amount = Column(Numeric(10, 2), default=0.0)

    # Engagement metrics
    engagement_score = Column(Integer, default=0)  # 0-100 based on giving frequency and consistency
    donor_tier = Column(String(20), default="bronze")  # bronze, silver, gold, platinum

    # Communication
    last_receipt_sent = Column(DateTime)
    receipt_count = Column(Integer, default=0)
    last_communication = Column(DateTime)

    # Metadata
    last_calculated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    lifetime_value = Column(Numeric(10, 2), default=0.0)  # Total projected value based on patterns

    # Relationships (defined in app.models.relationships)
    user = relationship("User", back_populates="donor_profile")

    def __repr__(self):
        return f"<DonorProfile for User {self.user_id}>"

# Note: User model relationships are defined in app.models.relationships.py to avoid circular imports