from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, Text, ForeignKey, Enum, Date, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.models.base import TenantModel

class DonationStatus(enum.Enum):
    """Donation status enum."""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"

class DonationType(enum.Enum):
    """Donation type enum."""
    ONE_TIME = "one_time"
    RECURRING = "recurring"
    PLEDGE = "pledge"

class DonationCategory(TenantModel):
    """Donation category model for classifying donations."""
    __tablename__ = "donation_category"

    name = Column(String(100), nullable=False, index=True)
    description = Column(Text)
    is_tax_deductible = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)

    # Relationships
    donations = relationship("Donation", back_populates="category")

    def __repr__(self):
        return f"<DonationCategory {self.name}>"

class DonationCampaign(TenantModel):
    """Donation campaign model for fundraising campaigns."""
    __tablename__ = "donation_campaign"

    name = Column(String(200), nullable=False, index=True)
    description = Column(Text)
    goal_amount = Column(Numeric(10, 2))
    current_amount = Column(Numeric(10, 2), default=0.0)
    start_date = Column(Date)
    end_date = Column(Date)
    is_active = Column(Boolean, default=True)
    featured = Column(Boolean, default=False)
    banner_image_url = Column(String(500))
    campaign_url = Column(String(500))

    # Relationships
    donations = relationship("Donation", back_populates="campaign")

    def __repr__(self):
        return f"<DonationCampaign {self.name}>"

class Donation(TenantModel):
    """Donation model tracking individual donations."""
    __tablename__ = "donation"

    # Donation details
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    donation_type = Column(Enum(DonationType), nullable=False, default=DonationType.ONE_TIME)
    status = Column(Enum(DonationStatus), nullable=False, default=DonationStatus.PENDING)

    # Donor information
    donor_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    donor_name = Column(String(200))  # For anonymous donations
    donor_email = Column(String(200))   # For anonymous donations
    is_anonymous = Column(Boolean, default=False)

    # Payment information
    payment_method_id = Column(Integer, ForeignKey('payment_method.id'))
    payment_transaction_id = Column(Integer, ForeignKey('payment_transaction.id'))
    payment_gateway = Column(String(50))  # stripe, paypal, etc.
    payment_gateway_id = Column(String(100))  # Gateway-specific ID

    # Classification
    category_id = Column(Integer, ForeignKey('donation_category.id'))
    campaign_id = Column(Integer, ForeignKey('donation_campaign.id'))

    # Tax and receipt information
    is_tax_deductible = Column(Boolean, default=True)
    tax_receipt_generated = Column(Boolean, default=False)
    tax_receipt_id = Column(Integer, ForeignKey('tax_receipt.id'))

    # Notes and metadata
    notes = Column(Text)
    dedication = Column(Text)  # For dedications
    recurring_donation_id = Column(Integer, ForeignKey('recurring_donation.id'))

    # Gateway-specific data
    gateway_data = Column(JSON)

    # Relationships
    donor = relationship("User", back_populates="donations")
    category = relationship("DonationCategory", back_populates="donations")
    campaign = relationship("DonationCampaign", back_populates="donations")
    payment_method = relationship("PaymentMethod", back_populates="donations")
    payment_transaction = relationship("PaymentTransaction", back_populates="donation")
    tax_receipt = relationship("TaxReceipt", back_populates="donations")
    recurring_donation = relationship("RecurringDonation", back_populates="donations")

    def __repr__(self):
        return f"<Donation {self.id} - {self.amount} {self.currency}>"

class RecurringDonation(TenantModel):
    """Recurring donation model for subscription-based giving."""
    __tablename__ = "recurring_donation"

    # Donor information
    donor_id = Column(Integer, ForeignKey('user.id'), nullable=False)

    # Recurring details
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    frequency = Column(String(20), nullable=False)  # monthly, weekly, bi-weekly, yearly
    interval_count = Column(Integer, default=1)  # Number of units between donations

    # Payment information
    payment_method_id = Column(Integer, ForeignKey('payment_method.id'), nullable=False)
    payment_gateway = Column(String(50), nullable=False)
    subscription_id = Column(String(100))  # Gateway subscription ID

    # Status and dates
    status = Column(Enum(DonationStatus), nullable=False, default=DonationStatus.PENDING)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date)  # For fixed-term subscriptions
    next_donation_date = Column(Date)
    last_donation_date = Column(Date)

    # Control
    is_active = Column(Boolean, default=True)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)

    # Classification
    category_id = Column(Integer, ForeignKey('donation_category.id'))
    campaign_id = Column(Integer, ForeignKey('donation_campaign.id'))

    # Metadata
    gateway_data = Column(JSON)
    cancellation_reason = Column(Text)

    # Relationships
    donor = relationship("User", back_populates="recurring_donations")
    payment_method = relationship("PaymentMethod", back_populates="recurring_donations")
    category = relationship("DonationCategory", back_populates="recurring_donations")
    campaign = relationship("DonationCampaign", back_populates="recurring_donations")
    donations = relationship("Donation", back_populates="recurring_donation")

    def __repr__(self):
        return f"<RecurringDonation {self.id} - {self.amount} {self.currency} ({self.frequency})>"