from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, Text, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.models.base import TenantModel
from app.models.user import User

class PaymentMethodType(enum.Enum):
    """Payment method type enum."""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    BANK_ACCOUNT = "bank_account"
    PAYPAL = "paypal"
    APPLE_PAY = "apple_pay"
    GOOGLE_PAY = "google_pay"
    ACH = "ach"
    WIRE_TRANSFER = "wire_transfer"
    CHECK = "check"
    CASH = "cash"

class PaymentMethodStatus(enum.Enum):
    """Payment method status enum."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXPIRED = "expired"
    FAILED = "failed"
    PENDING = "pending"

class CardType(enum.Enum):
    """Credit card type enum."""
    VISA = "visa"
    MASTERCARD = "mastercard"
    AMERICAN_EXPRESS = "american_express"
    DISCOVER = "discover"
    JCB = "jcb"
    DINERS_CLUB = "diners_club"
    UNIONPAY = "unionpay"
    UNKNOWN = "unknown"

class PaymentGateway(enum.Enum):
    """Payment gateway enum."""
    STRIPE = "stripe"
    PAYPAL = "paypal"
    SQUARE = "square"
    AUTHORIZE_NET = "authorize_net"
    BRAintree = "braintree"

class PaymentMethod(TenantModel):
    """Payment method model for storing payment method details."""
    __tablename__ = "payment_method"

    # User and basic info
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    method_type = Column(Enum(PaymentMethodType), nullable=False)
    gateway = Column(Enum(PaymentGateway), nullable=False)
    gateway_id = Column(String(100), nullable=False)  # Gateway-specific ID
    status = Column(Enum(PaymentMethodStatus), default=PaymentMethodStatus.ACTIVE)

    # Card details (for card payments)
    card_type = Column(Enum(CardType))
    card_last4 = Column(String(4))
    card_exp_month = Column(Integer)
    card_exp_year = Column(Integer)
    cardholder_name = Column(String(200))

    # Bank details (for ACH/bank payments)
    bank_name = Column(String(100))
    bank_account_last4 = Column(String(4))
    bank_account_type = Column(String(20))  # checking, savings

    # PayPal details
    paypal_email = Column(String(200))

    # Usage and metadata
    is_default = Column(Boolean, default=False)
    nickname = Column(String(100))  # User-friendly name for the payment method
    billing_address = Column(JSON)  # JSON object with billing address
    gateway_metadata = Column(JSON)  # Additional gateway-specific data

    # Validity
    expires_at = Column(DateTime)
    last_used = Column(DateTime)
    failed_attempts = Column(Integer, default=0)

    # Relationships
    user = relationship("User", back_populates="payment_methods")
    donations = relationship("Donation", back_populates="payment_method")
    recurring_donations = relationship("RecurringDonation", back_populates="payment_method")
    transactions = relationship("PaymentTransaction", back_populates="payment_method")

    def __repr__(self):
        return f"<PaymentMethod {self.gateway_id} ({self.method_type.value})>"

class PaymentTransactionStatus(enum.Enum):
    """Payment transaction status enum."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    DISPUTED = "disputed"

class PaymentTransaction(TenantModel):
    """Payment transaction model for tracking all payment attempts."""
    __tablename__ = "payment_transaction"

    # Basic info
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    gateway = Column(Enum(PaymentGateway), nullable=False)
    gateway_transaction_id = Column(String(100), nullable=False)
    status = Column(Enum(PaymentTransactionStatus), nullable=False, default=PaymentTransactionStatus.PENDING)

    # Relationships
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    payment_method_id = Column(Integer, ForeignKey('payment_method.id'), nullable=True)
    donation_id = Column(Integer, ForeignKey('donation.id'), nullable=True)

    # Gateway details
    gateway_response = Column(JSON)  # Full gateway response
    gateway_fee = Column(Numeric(10, 2), default=0.0)
    net_amount = Column(Numeric(10, 2))  # Amount after fees

    # Security
    ip_address = Column(String(45))
    user_agent = Column(String(500))
    risk_score = Column(Integer, default=0)  # 0-100 risk assessment

    # Error handling
    error_code = Column(String(50))
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)

    # Settlement
    settled_at = Column(DateTime)
    settlement_id = Column(String(100))

    # Metadata
    description = Column(Text)
    gateway_metadata = Column(JSON)

    # Relationships
    user = relationship("User", back_populates="payment_transactions")
    payment_method = relationship("PaymentMethod", back_populates="transactions")
    donation = relationship("Donation", back_populates="payment_transaction")
    refunds = relationship("PaymentRefund", back_populates="transaction")

    def __repr__(self):
        return f"<PaymentTransaction {self.gateway_transaction_id} ({self.status.value})>"

class PaymentWebhook(TenantModel):
    """Payment webhook model for tracking webhook events."""
    __tablename__ = "payment_webhook"

    # Basic info
    gateway = Column(Enum(PaymentGateway), nullable=False)
    event_type = Column(String(100), nullable=False)
    gateway_event_id = Column(String(100), nullable=False, unique=True)

    # Processing
    processed = Column(Boolean, default=False)
    processed_at = Column(DateTime)
    processing_error = Column(Text)

    # Security
    signature = Column(String(500))  # Webhook signature for verification
    verified = Column(Boolean, default=False)

    # Data
    payload = Column(JSON, nullable=False)  # Full webhook payload
    headers = Column(JSON)  # HTTP headers from webhook

    # Metadata
    source_ip = Column(String(45))
    user_agent = Column(String(500))
    retry_count = Column(Integer, default=0)

    # Relationships
    related_transaction_id = Column(Integer, ForeignKey('payment_transaction.id'), nullable=True)
    related_transaction = relationship("PaymentTransaction", foreign_keys=[related_transaction_id])

    def __repr__(self):
        return f"<PaymentWebhook {self.gateway_event_id} ({self.event_type})>"

class PaymentRefundStatus(enum.Enum):
    """Payment refund status enum."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class PaymentRefundReason(enum.Enum):
    """Payment refund reason enum."""
    DUPLICATE = "duplicate"
    FRAUDULENT = "fraudulent"
    REQUESTED_BY_CUSTOMER = "requested_by_customer"
    EXPRESSED_UNSATISFACTION = "expressed_dissatisfaction"
    CANCELED = "canceled"
    REFUND_POLICY_EXCEEDED = "refund_policy_exceeded"
    OTHER = "other"

class PaymentRefund(TenantModel):
    """Payment refund model for tracking refunds."""
    __tablename__ = "payment_refund"

    # Basic info
    transaction_id = Column(Integer, ForeignKey('payment_transaction.id'), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="USD")
    gateway = Column(Enum(PaymentGateway), nullable=False)
    gateway_refund_id = Column(String(100), nullable=False)
    status = Column(Enum(PaymentRefundStatus), nullable=False, default=PaymentRefundStatus.PENDING)

    # Details
    reason = Column(Enum(PaymentRefundReason), nullable=False)
    reason_notes = Column(Text)
    processed_by = Column(Integer, ForeignKey('user.id'), nullable=True)  # User who processed refund

    # Gateway response
    gateway_response = Column(JSON)
    gateway_fee = Column(Numeric(10, 2), default=0.0)
    net_refund_amount = Column(Numeric(10, 2))

    # Settlement
    settled_at = Column(DateTime)

    # Metadata
    gateway_metadata = Column(JSON)

    # Relationships
    transaction = relationship("PaymentTransaction", back_populates="refunds")
    processor = relationship("User", foreign_keys=[processed_by])

    def __repr__(self):
        return f"<PaymentRefund {self.gateway_refund_id} ({self.status.value})>"

# Note: User model relationships are defined in app.models.relationships.py to avoid circular imports