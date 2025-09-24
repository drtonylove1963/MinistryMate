from .base import BaseModel, TenantMixin
from .church import Church
from .user import User, UserRole
from .role import Role, Permission, user_role, role_permission
from .member import Member, MemberStatus, Gender

# Donation models
from .donation import (
    DonationStatus, DonationType, DonationCategory, DonationCampaign,
    Donation, RecurringDonation
)

# Donor models
from .donor import (
    DonorPreferences, DonorTaxInformation, DonorProfile
)

# Payment models
from .payment import (
    PaymentMethodType, PaymentMethodStatus, CardType, PaymentGateway,
    PaymentMethod, PaymentTransactionStatus, PaymentTransaction,
    PaymentWebhook, PaymentRefundStatus, PaymentRefundReason, PaymentRefund
)

# Financial models
from .financial import (
    ReportType, ReportStatus, ReportFormat, TaxReceiptStatus,
    FinancialReport, TaxReceipt, DonationSummary, FinancialMetric
)

# Configure relationships after all models are imported
from .relationships import configure_relationships

# Initialize relationships
configure_relationships()

__all__ = [
    # Base models
    "BaseModel",
    "TenantMixin",

    # Core models
    "Church",
    "User",
    "UserRole",
    "Role",
    "Permission",
    "Member",
    "MemberStatus",
    "Gender",

    # Donation models
    "DonationStatus",
    "DonationType",
    "DonationCategory",
    "DonationCampaign",
    "Donation",
    "RecurringDonation",

    # Donor models
    "DonorPreferences",
    "DonorTaxInformation",
    "DonorProfile",

    # Payment models
    "PaymentMethodType",
    "PaymentMethodStatus",
    "CardType",
    "PaymentGateway",
    "PaymentMethod",
    "PaymentTransactionStatus",
    "PaymentTransaction",
    "PaymentWebhook",
    "PaymentRefundStatus",
    "PaymentRefundReason",
    "PaymentRefund",

    # Financial models
    "ReportType",
    "ReportStatus",
    "ReportFormat",
    "TaxReceiptStatus",
    "FinancialReport",
    "TaxReceipt",
    "DonationSummary",
    "FinancialMetric"
]