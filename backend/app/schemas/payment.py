from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator, EmailStr
from decimal import Decimal

from app.models.payment import PaymentMethodType, PaymentMethodStatus, CardType, PaymentGateway, PaymentTransactionStatus, PaymentRefundStatus, PaymentRefundReason

# Payment Method Schemas
class PaymentMethodBase(BaseModel):
    method_type: PaymentMethodType = Field(..., description="Payment method type")
    gateway: PaymentGateway = Field(..., description="Payment gateway")
    gateway_id: str = Field(..., min_length=1, max_length=100, description="Gateway-specific identifier")
    status: PaymentMethodStatus = Field(PaymentMethodStatus.ACTIVE, description="Payment method status")
    is_default: bool = Field(False, description="Whether this is the default payment method")
    nickname: Optional[str] = Field(None, max_length=100, description="User-friendly name for payment method")
    billing_address: Optional[Dict[str, Any]] = Field(None, description="Billing address information")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional gateway-specific data")

class PaymentMethodCardDetails(BaseModel):
    card_type: CardType = Field(..., description="Card type")
    card_last4: str = Field(..., min_length=4, max_length=4, description="Last 4 digits of card")
    card_exp_month: int = Field(..., ge=1, le=12, description="Card expiration month")
    card_exp_year: int = Field(..., ge=datetime.now().year, le=datetime.now().year + 20, description="Card expiration year")
    cardholder_name: Optional[str] = Field(None, max_length=200, description="Cardholder name")

    @field_validator('card_last4')
    def validate_last4(cls, v):
        if not v.isdigit():
            raise ValueError('Last 4 digits must be numeric')
        return v

class PaymentMethodBankDetails(BaseModel):
    bank_name: Optional[str] = Field(None, max_length=100, description="Bank name")
    bank_account_last4: str = Field(..., min_length=4, max_length=4, description="Last 4 digits of account")
    bank_account_type: str = Field(..., description="Account type (checking, savings)")

    @field_validator('bank_account_last4')
    def validate_last4(cls, v):
        if not v.isdigit():
            raise ValueError('Last 4 digits must be numeric')
        return v

    @field_validator('bank_account_type')
    def validate_account_type(cls, v):
        allowed_types = ['checking', 'savings']
        if v not in allowed_types:
            raise ValueError(f'Account type must be one of: {allowed_types}')
        return v

class PaymentMethodPayPalDetails(BaseModel):
    paypal_email: EmailStr = Field(..., description="PayPal email address")

class PaymentMethodCreate(PaymentMethodBase):
    user_id: int = Field(..., description="User ID")
    card_details: Optional[PaymentMethodCardDetails] = Field(None, description="Card payment details")
    bank_details: Optional[PaymentMethodBankDetails] = Field(None, description="Bank payment details")
    paypal_details: Optional[PaymentMethodPayPalDetails] = Field(None, description="PayPal payment details")

    @field_validator('card_details')
    def validate_card_details(cls, v, values):
        method_type = values.get('method_type')
        if method_type in [PaymentMethodType.CREDIT_CARD, PaymentMethodType.DEBIT_CARD] and not v:
            raise ValueError('Card details are required for credit/debit card payment methods')
        return v

    @field_validator('bank_details')
    def validate_bank_details(cls, v, values):
        method_type = values.get('method_type')
        if method_type in [PaymentMethodType.BANK_ACCOUNT, PaymentMethodType.ACH] and not v:
            raise ValueError('Bank details are required for bank account/ACH payment methods')
        return v

    @field_validator('paypal_details')
    def validate_paypal_details(cls, v, values):
        method_type = values.get('method_type')
        if method_type == PaymentMethodType.PAYPAL and not v:
            raise ValueError('PayPal details are required for PayPal payment method')
        return v

class PaymentMethodUpdate(BaseModel):
    status: Optional[PaymentMethodStatus] = Field(None, description="Payment method status")
    is_default: Optional[bool] = Field(None, description="Whether this is the default payment method")
    nickname: Optional[str] = Field(None, max_length=100, description="User-friendly name for payment method")
    billing_address: Optional[Dict[str, Any]] = Field(None, description="Billing address information")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional gateway-specific data")

class PaymentMethodResponse(PaymentMethodBase):
    id: int = Field(..., description="Payment method ID")
    user_id: int = Field(..., description="User ID")
    tenant_id: int = Field(..., description="Tenant ID")
    card_type: Optional[CardType] = Field(None, description="Card type")
    card_last4: Optional[str] = Field(None, description="Last 4 digits of card")
    card_exp_month: Optional[int] = Field(None, description="Card expiration month")
    card_exp_year: Optional[int] = Field(None, description="Card expiration year")
    cardholder_name: Optional[str] = Field(None, description="Cardholder name")
    bank_name: Optional[str] = Field(None, description="Bank name")
    bank_account_last4: Optional[str] = Field(None, description="Last 4 digits of bank account")
    bank_account_type: Optional[str] = Field(None, description="Bank account type")
    paypal_email: Optional[str] = Field(None, description="PayPal email address")
    expires_at: Optional[datetime] = Field(None, description="Expiration date")
    last_used: Optional[datetime] = Field(None, description="Last used date")
    failed_attempts: int = Field(0, description="Number of failed attempts")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

# Payment Transaction Schemas
class PaymentTransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0, description="Transaction amount")
    currency: str = Field("USD", min_length=3, max_length=3, description="Currency code")
    gateway: PaymentGateway = Field(..., description="Payment gateway")
    gateway_transaction_id: str = Field(..., min_length=1, max_length=100, description="Gateway transaction ID")
    status: PaymentTransactionStatus = Field(PaymentTransactionStatus.PENDING, description="Transaction status")
    description: Optional[str] = Field(None, description="Transaction description")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional transaction metadata")

    @field_validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Transaction amount must be greater than 0')
        if v > 1000000:  # $1,000,000 limit
            raise ValueError('Transaction amount cannot exceed $1,000,000')
        return v

class PaymentTransactionCreate(PaymentTransactionBase):
    user_id: int = Field(..., description="User ID")
    payment_method_id: Optional[int] = Field(None, description="Payment method ID")
    donation_id: Optional[int] = Field(None, description="Associated donation ID")
    ip_address: Optional[str] = Field(None, description="Client IP address")
    user_agent: Optional[str] = Field(None, description="Client user agent")

class PaymentTransactionUpdate(BaseModel):
    status: Optional[PaymentTransactionStatus] = Field(None, description="Transaction status")
    gateway_response: Optional[Dict[str, Any]] = Field(None, description="Gateway response data")
    gateway_fee: Optional[Decimal] = Field(None, ge=0, description="Gateway processing fee")
    net_amount: Optional[Decimal] = Field(None, description="Net amount after fees")
    ip_address: Optional[str] = Field(None, description="Client IP address")
    user_agent: Optional[str] = Field(None, description="Client user agent")
    risk_score: Optional[int] = Field(None, ge=0, le=100, description="Risk assessment score")
    error_code: Optional[str] = Field(None, description="Error code if transaction failed")
    error_message: Optional[str] = Field(None, description="Error message if transaction failed")
    retry_count: Optional[int] = Field(None, ge=0, description="Number of retry attempts")
    settled_at: Optional[datetime] = Field(None, description="Settlement date")
    settlement_id: Optional[str] = Field(None, description="Gateway settlement ID")
    description: Optional[str] = Field(None, description="Transaction description")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional transaction metadata")

class PaymentTransactionResponse(PaymentTransactionBase):
    id: int = Field(..., description="Transaction ID")
    user_id: int = Field(..., description="User ID")
    tenant_id: int = Field(..., description="Tenant ID")
    payment_method_id: Optional[int] = Field(None, description="Payment method ID")
    donation_id: Optional[int] = Field(None, description="Associated donation ID")
    gateway_response: Optional[Dict[str, Any]] = Field(None, description="Gateway response data")
    gateway_fee: Decimal = Field(0, description="Gateway processing fee")
    net_amount: Optional[Decimal] = Field(None, description="Net amount after fees")
    ip_address: Optional[str] = Field(None, description="Client IP address")
    user_agent: Optional[str] = Field(None, description="Client user agent")
    risk_score: int = Field(0, description="Risk assessment score")
    error_code: Optional[str] = Field(None, description="Error code if transaction failed")
    error_message: Optional[str] = Field(None, description="Error message if transaction failed")
    retry_count: int = Field(0, description="Number of retry attempts")
    settled_at: Optional[datetime] = Field(None, description="Settlement date")
    settlement_id: Optional[str] = Field(None, description="Gateway settlement ID")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

# Payment Webhook Schemas
class PaymentWebhookBase(BaseModel):
    gateway: PaymentGateway = Field(..., description="Payment gateway")
    event_type: str = Field(..., min_length=1, max_length=100, description="Webhook event type")
    gateway_event_id: str = Field(..., min_length=1, max_length=100, description="Gateway event ID")
    payload: Dict[str, Any] = Field(..., description="Webhook payload data")
    headers: Optional[Dict[str, Any]] = Field(None, description="HTTP headers from webhook")
    source_ip: Optional[str] = Field(None, description="Source IP address")
    user_agent: Optional[str] = Field(None, description="Client user agent")

class PaymentWebhookCreate(PaymentWebhookBase):
    signature: Optional[str] = Field(None, max_length=500, description="Webhook signature for verification")
    related_transaction_id: Optional[int] = Field(None, description="Related transaction ID")

class PaymentWebhookUpdate(BaseModel):
    processed: Optional[bool] = Field(None, description="Whether webhook has been processed")
    processed_at: Optional[datetime] = Field(None, description="Processing timestamp")
    processing_error: Optional[str] = Field(None, description="Processing error message")
    verified: Optional[bool] = Field(None, description="Whether webhook signature was verified")
    retry_count: Optional[int] = Field(None, ge=0, description="Number of retry attempts")

class PaymentWebhookResponse(PaymentWebhookBase):
    id: int = Field(..., description="Webhook ID")
    tenant_id: int = Field(..., description="Tenant ID")
    processed: bool = Field(False, description="Whether webhook has been processed")
    processed_at: Optional[datetime] = Field(None, description="Processing timestamp")
    processing_error: Optional[str] = Field(None, description="Processing error message")
    signature: Optional[str] = Field(None, description="Webhook signature for verification")
    verified: bool = Field(False, description="Whether webhook signature was verified")
    retry_count: int = Field(0, description="Number of retry attempts")
    related_transaction_id: Optional[int] = Field(None, description="Related transaction ID")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

# Payment Refund Schemas
class PaymentRefundBase(BaseModel):
    amount: Decimal = Field(..., gt=0, description="Refund amount")
    currency: str = Field("USD", min_length=3, max_length=3, description="Currency code")
    gateway: PaymentGateway = Field(..., description="Payment gateway")
    gateway_refund_id: str = Field(..., min_length=1, max_length=100, description="Gateway refund ID")
    status: PaymentRefundStatus = Field(PaymentRefundStatus.PENDING, description="Refund status")
    reason: PaymentRefundReason = Field(..., description="Reason for refund")
    reason_notes: Optional[str] = Field(None, description="Additional refund reason notes")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional refund metadata")

    @field_validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Refund amount must be greater than 0')
        if v > 1000000:  # $1,000,000 limit
            raise ValueError('Refund amount cannot exceed $1,000,000')
        return v

class PaymentRefundCreate(PaymentRefundBase):
    transaction_id: int = Field(..., description="Associated transaction ID")
    processed_by: Optional[int] = Field(None, description="User who processed the refund")

class PaymentRefundUpdate(BaseModel):
    status: Optional[PaymentRefundStatus] = Field(None, description="Refund status")
    gateway_response: Optional[Dict[str, Any]] = Field(None, description="Gateway response data")
    gateway_fee: Optional[Decimal] = Field(None, ge=0, description="Gateway processing fee")
    net_refund_amount: Optional[Decimal] = Field(None, description="Net refund amount after fees")
    settled_at: Optional[datetime] = Field(None, description="Settlement date")
    reason_notes: Optional[str] = Field(None, description="Additional refund reason notes")
    processed_by: Optional[int] = Field(None, description="User who processed the refund")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional refund metadata")

class PaymentRefundResponse(PaymentRefundBase):
    id: int = Field(..., description="Refund ID")
    tenant_id: int = Field(..., description="Tenant ID")
    transaction_id: int = Field(..., description="Associated transaction ID")
    gateway_response: Optional[Dict[str, Any]] = Field(None, description="Gateway response data")
    gateway_fee: Decimal = Field(0, description="Gateway processing fee")
    net_refund_amount: Optional[Decimal] = Field(None, description="Net refund amount after fees")
    settled_at: Optional[datetime] = Field(None, description="Settlement date")
    processed_by: Optional[int] = Field(None, description="User who processed the refund")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

# List and Filter Schemas
class PaymentMethodListFilter(BaseModel):
    method_type: Optional[PaymentMethodType] = Field(None, description="Filter by payment method type")
    gateway: Optional[PaymentGateway] = Field(None, description="Filter by payment gateway")
    status: Optional[PaymentMethodStatus] = Field(None, description="Filter by status")
    is_default: Optional[bool] = Field(None, description="Filter by default status")
    expires_before: Optional[date] = Field(None, description="Filter by expiration date")
    user_id: Optional[int] = Field(None, description="Filter by user")

class PaymentTransactionListFilter(BaseModel):
    status: Optional[PaymentTransactionStatus] = Field(None, description="Filter by status")
    gateway: Optional[PaymentGateway] = Field(None, description="Filter by gateway")
    user_id: Optional[int] = Field(None, description="Filter by user")
    payment_method_id: Optional[int] = Field(None, description="Filter by payment method")
    donation_id: Optional[int] = Field(None, description="Filter by donation")
    date_from: Optional[date] = Field(None, description="Filter from date")
    date_to: Optional[date] = Field(None, description="Filter to date")
    min_amount: Optional[Decimal] = Field(None, ge=0, description="Minimum amount")
    max_amount: Optional[Decimal] = Field(None, ge=0, description="Maximum amount")
    currency: Optional[str] = Field(None, min_length=3, max_length=3, description="Currency code")
    risk_score_min: Optional[int] = Field(None, ge=0, le=100, description="Minimum risk score")
    risk_score_max: Optional[int] = Field(None, ge=0, le=100, description="Maximum risk score")

class PaymentRefundListFilter(BaseModel):
    status: Optional[PaymentRefundStatus] = Field(None, description="Filter by status")
    gateway: Optional[PaymentGateway] = Field(None, description="Filter by gateway")
    transaction_id: Optional[int] = Field(None, description="Filter by transaction")
    date_from: Optional[date] = Field(None, description="Filter from date")
    date_to: Optional[date] = Field(None, description="Filter to date")
    min_amount: Optional[Decimal] = Field(None, ge=0, description="Minimum amount")
    max_amount: Optional[Decimal] = Field(None, ge=0, description="Maximum amount")
    reason: Optional[PaymentRefundReason] = Field(None, description="Filter by refund reason")
    processed_by: Optional[int] = Field(None, description="Filter by processor")

# Analytics Schemas
class PaymentMethodAnalytics(BaseModel):
    payment_method_id: int = Field(..., description="Payment method ID")
    method_type: PaymentMethodType = Field(..., description="Payment method type")
    gateway: PaymentGateway = Field(..., description="Payment gateway")
    total_transactions: int = Field(0, description="Total number of transactions")
    total_amount: Decimal = Field(0, description="Total transaction amount")
    successful_transactions: int = Field(0, description="Number of successful transactions")
    failed_transactions: int = Field(0, description="Number of failed transactions")
    success_rate: float = Field(0, description="Success rate percentage")
    average_transaction_amount: Decimal = Field(0, description="Average transaction amount")
    last_used: Optional[datetime] = Field(None, description="Last used date")

class PaymentGatewayAnalytics(BaseModel):
    gateway: PaymentGateway = Field(..., description="Payment gateway")
    total_transactions: int = Field(0, description="Total number of transactions")
    total_amount: Decimal = Field(0, description="Total transaction amount")
    total_fees: Decimal = Field(0, description="Total gateway fees")
    net_amount: Decimal = Field(0, description="Net amount after fees")
    successful_transactions: int = Field(0, description="Number of successful transactions")
    failed_transactions: int = Field(0, description="Number of failed transactions")
    refunded_transactions: int = Field(0, description="Number of refunded transactions")
    disputed_transactions: int = Field(0, description="Number of disputed transactions")
    success_rate: float = Field(0, description="Success rate percentage")
    refund_rate: float = Field(0, description="Refund rate percentage")
    dispute_rate: float = Field(0, description="Dispute rate percentage")
    average_transaction_amount: Decimal = Field(0, description="Average transaction amount")
    average_fee: Decimal = Field(0, description="Average fee amount")

class PaymentRiskAnalytics(BaseModel):
    total_transactions: int = Field(0, description="Total number of transactions")
    high_risk_transactions: int = Field(0, description="Number of high-risk transactions")
    medium_risk_transactions: int = Field(0, description="Number of medium-risk transactions")
    low_risk_transactions: int = Field(0, description="Number of low-risk transactions")
    average_risk_score: float = Field(0, description="Average risk score")
    blocked_transactions: int = Field(0, description="Number of blocked transactions")
    fraud_attempts: int = Field(0, description="Number of fraud attempts detected")
    chargebacks: int = Field(0, description="Number of chargebacks")

class PaymentSummary(BaseModel):
    total_methods: int = Field(0, description="Total number of payment methods")
    active_methods: int = Field(0, description="Number of active payment methods")
    expired_methods: int = Field(0, description="Number of expired payment methods")
    total_transactions: int = Field(0, description="Total number of transactions")
    total_volume: Decimal = Field(0, description="Total transaction volume")
    total_fees: Decimal = Field(0, description="Total gateway fees")
    net_volume: Decimal = Field(0, description="Net volume after fees")
    total_refunds: int = Field(0, description="Total number of refunds")
    refund_amount: Decimal = Field(0, description="Total refund amount")
    success_rate: float = Field(0, description="Overall success rate")
    average_transaction_value: Decimal = Field(0, description="Average transaction value")