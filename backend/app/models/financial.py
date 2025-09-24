from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, Text, ForeignKey, Enum, Date, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, date
import enum

from app.models.base import TenantModel
from app.models.user import User

class ReportType(enum.Enum):
    """Report type enum."""
    DONATION_SUMMARY = "donation_summary"
    TAX_RECEIPT = "tax_receipt"
    FINANCIAL_STATEMENT = "financial_statement"
    DONOR_ANALYTICS = "donor_analytics"
    CAMPAIGN_REPORT = "campaign_report"
    RECURRING_DONATIONS = "recurring_donations"
    GIVING_TRENDS = "giving_trends"
    ANNUAL_REPORT = "annual_report"

class ReportStatus(enum.Enum):
    """Report status enum."""
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"
    EXPIRED = "expired"

class ReportFormat(enum.Enum):
    """Report format enum."""
    PDF = "pdf"
    EXCEL = "excel"
    CSV = "csv"
    JSON = "json"

class TaxReceiptStatus(enum.Enum):
    """Tax receipt status enum."""
    DRAFT = "draft"
    GENERATED = "generated"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"

class FinancialReport(TenantModel):
    """Financial report model for generated reports."""
    __tablename__ = "financial_report"

    # Basic info
    report_type = Column(Enum(ReportType), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    format = Column(Enum(ReportFormat), nullable=False, default=ReportFormat.PDF)
    status = Column(Enum(ReportStatus), nullable=False, default=ReportStatus.PENDING)

    # Date range
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    # Generation details
    generated_by = Column(Integer, ForeignKey('user.id'), nullable=False)
    generated_at = Column(DateTime)
    completed_at = Column(DateTime)

    # File information
    file_path = Column(String(500))
    file_size = Column(Integer)  # Size in bytes
    file_hash = Column(String(64))  # SHA-256 hash for integrity

    # Configuration
    config = Column(JSON)  # Report configuration parameters
    filters = Column(JSON)  # Applied filters
    report_metadata = Column(JSON)  # Additional report metadata

    # Statistics
    record_count = Column(Integer, default=0)
    total_amount = Column(Numeric(10, 2), default=0.0)

    # Access control
    is_public = Column(Boolean, default=False)
    access_level = Column(String(20), default="admin")  # admin, staff, leadership

    # Expiration
    expires_at = Column(DateTime)
    retention_days = Column(Integer, default=365)  # Days to retain report

    # Error handling
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)

    # Relationships
    generator = relationship("User", back_populates="generated_reports")

    def __repr__(self):
        return f"<FinancialReport {self.title} ({self.report_type.value})>"

class TaxReceipt(TenantModel):
    """Tax receipt model for tax-deductible donations."""
    __tablename__ = "tax_receipt"

    # Basic info
    receipt_number = Column(String(50), nullable=False, unique=True)
    receipt_year = Column(Integer, nullable=False)  # Tax year
    status = Column(Enum(TaxReceiptStatus), nullable=False, default=TaxReceiptStatus.DRAFT)

    # Organization info
    organization_name = Column(String(200), nullable=False)
    organization_address = Column(Text)
    organization_phone = Column(String(50))
    organization_email = Column(String(200))

    # Donor info
    donor_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    donor_name = Column(String(200), nullable=False)
    donor_address = Column(Text)
    donor_city = Column(String(100))
    donor_state_province = Column(String(100))
    donor_postal_code = Column(String(20))
    donor_country = Column(String(2), default="US")

    # Tax details
    tax_id = Column(String(50))  # Donor tax ID
    is_business = Column(Boolean, default=False)
    business_name = Column(String(200))
    business_tax_id = Column(String(50))

    # Receipt details
    total_amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    tax_deductible_amount = Column(Numeric(10, 2), nullable=False)
    receipt_date = Column(DateTime, default=datetime.utcnow)

    # Generation and delivery
    generated_by = Column(Integer, ForeignKey('user.id'), nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime)
    delivered_at = Column(DateTime)
    delivery_method = Column(String(20), default="email")  # email, print, both

    # File information
    file_path = Column(String(500))
    file_size = Column(Integer)
    file_hash = Column(String(64))

    # Legal and compliance
    signature_name = Column(String(200))
    signature_title = Column(String(200))
    signature_date = Column(DateTime)
    notes = Column(Text)

    # Metadata
    receipt_metadata = Column(JSON)  # Additional receipt metadata

    # Relationships
    donor = relationship("User", back_populates="tax_receipts")
    generator = relationship("User", foreign_keys=[generated_by], back_populates="generated_tax_receipts")
    donations = relationship("Donation", back_populates="tax_receipt")

    def __repr__(self):
        return f"<TaxReceipt {self.receipt_number} ({self.receipt_year})>"

class DonationSummary(TenantModel):
    """Donation summary model for aggregated donation data."""
    __tablename__ = "donation_summary"

    # Time period
    summary_date = Column(Date, nullable=False, index=True)
    summary_type = Column(String(20), nullable=False)  # daily, weekly, monthly, yearly

    # Aggregated data
    total_donations = Column(Integer, default=0)
    total_amount = Column(Numeric(10, 2), default=0.0)
    tax_deductible_amount = Column(Numeric(10, 2), default=0.0)
    average_donation = Column(Numeric(10, 2), default=0.0)

    # Gateway breakdown
    gateway_breakdown = Column(JSON)  # { "stripe": { "count": 100, "amount": 5000.0 }, ... }

    # Type breakdown
    type_breakdown = Column(JSON)  # { "one_time": { "count": 80, "amount": 4000.0 }, ... }

    # Category breakdown
    category_breakdown = Column(JSON)  # { "general": { "count": 50, "amount": 2500.0 }, ... }

    # Campaign breakdown
    campaign_breakdown = Column(JSON)  # { "building_fund": { "count": 30, "amount": 1500.0 }, ... }

    # New vs returning donors
    new_donor_count = Column(Integer, default=0)
    new_donor_amount = Column(Numeric(10, 2), default=0.0)
    returning_donor_count = Column(Integer, default=0)
    returning_donor_amount = Column(Numeric(10, 2), default=0.0)

    # Recurring donations
    recurring_count = Column(Integer, default=0)
    recurring_amount = Column(Numeric(10, 2), default=0.0)

    # Geographic data
    geographic_breakdown = Column(JSON)  # { "US": { "count": 90, "amount": 4500.0 }, ... }

    # Calculated fields
    growth_rate = Column(Numeric(5, 2))  # Percentage growth from previous period
    retention_rate = Column(Numeric(5, 2))  # Percentage of returning donors

    # Metadata
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    calculation_method = Column(String(50), default="automatic")  # automatic, manual

    def __repr__(self):
        return f"<DonationSummary {self.summary_date} ({self.summary_type})>"

class FinancialMetric(TenantModel):
    """Financial metrics model for KPI tracking."""
    __tablename__ = "financial_metric"

    # Metric identification
    metric_name = Column(String(100), nullable=False)
    metric_category = Column(String(50), nullable=False)  # revenue, engagement, efficiency, growth
    metric_type = Column(String(20), nullable=False)  # gauge, counter, percentage

    # Time period
    metric_date = Column(Date, nullable=False)
    period_type = Column(String(20), nullable=False)  # daily, weekly, monthly, yearly

    # Values
    current_value = Column(Numeric(10, 2), nullable=False)
    previous_value = Column(Numeric(10, 2))
    target_value = Column(Numeric(10, 2))
    variance = Column(Numeric(10, 2))  # Difference from target
    variance_percentage = Column(Numeric(5, 2))  # Percentage variance

    # Context
    unit = Column(String(20))  # dollars, percentage, count
    trend = Column(String(10))  # up, down, stable
    trend_direction = Column(Integer)  # -1, 0, 1

    # Configuration
    is_active = Column(Boolean, default=True)
    display_order = Column(Integer, default=0)
    display_group = Column(String(50))

    # Metadata
    description = Column(Text)
    calculation_method = Column(Text)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<FinancialMetric {self.metric_name} ({self.metric_date})>"

# Add relationships to User model
User.generated_reports = relationship("FinancialReport", back_populates="generator")
User.tax_receipts = relationship("TaxReceipt", foreign_keys="TaxReceipt.donor_id", back_populates="donor")
User.generated_tax_receipts = relationship("TaxReceipt", foreign_keys="TaxReceipt.generated_by", back_populates="generator")