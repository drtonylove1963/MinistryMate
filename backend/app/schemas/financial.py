from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator
from decimal import Decimal

from app.models.financial import ReportType, ReportStatus, ReportFormat, TaxReceiptStatus

# Financial Report Schemas
class FinancialReportRequest(BaseModel):
    report_type: ReportType = Field(..., description="Type of report to generate")
    title: str = Field(..., min_length=1, max_length=200, description="Report title")
    description: Optional[str] = Field(None, description="Report description")
    format: ReportFormat = Field(ReportFormat.PDF, description="Report format")
    start_date: date = Field(..., description="Report start date")
    end_date: date = Field(..., description="Report end date")
    config: Optional[Dict[str, Any]] = Field(None, description="Report configuration")
    filters: Optional[Dict[str, Any]] = Field(None, description="Report filters")
    is_public: bool = Field(False, description="Whether report is publicly accessible")
    access_level: str = Field("admin", description="Access control level")
    retention_days: int = Field(365, ge=1, le=3650, description="Days to retain report")

    @field_validator('end_date')
    def validate_end_date(cls, v, values):
        if 'start_date' in values and values['start_date']:
            if v < values['start_date']:
                raise ValueError('End date must be after start date')
        return v

    @field_validator('access_level')
    def validate_access_level(cls, v):
        allowed_levels = ['admin', 'staff', 'leadership']
        if v not in allowed_levels:
            raise ValueError(f'Access level must be one of: {allowed_levels}')
        return v

class FinancialReportResponse(BaseModel):
    id: int = Field(..., description="Report ID")
    report_type: ReportType = Field(..., description="Report type")
    title: str = Field(..., description="Report title")
    description: Optional[str] = Field(None, description="Report description")
    format: ReportFormat = Field(..., description="Report format")
    status: ReportStatus = Field(..., description="Report status")
    start_date: date = Field(..., description="Report start date")
    end_date: date = Field(..., description="Report end date")
    generated_by: int = Field(..., description="User who generated the report")
    generated_at: Optional[datetime] = Field(None, description="Generation timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    file_path: Optional[str] = Field(None, description="Report file path")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    file_hash: Optional[str] = Field(None, description="File SHA-256 hash")
    config: Optional[Dict[str, Any]] = Field(None, description="Report configuration")
    filters: Optional[Dict[str, Any]] = Field(None, description="Applied filters")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Report metadata")
    record_count: int = Field(0, description="Number of records in report")
    total_amount: Decimal = Field(0, description="Total amount in report")
    is_public: bool = Field(False, description="Whether report is publicly accessible")
    access_level: str = Field("admin", description="Access control level")
    expires_at: Optional[datetime] = Field(None, description="Report expiration date")
    retention_days: int = Field(365, description="Days to retain report")
    error_message: Optional[str] = Field(None, description="Error message if generation failed")
    retry_count: int = Field(0, description="Number of retry attempts")
    tenant_id: int = Field(..., description="Tenant ID")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

class TaxReceiptRequest(BaseModel):
    donor_id: int = Field(..., description="Donor user ID")
    receipt_year: int = Field(..., ge=2000, le=2100, description="Tax year for receipt")
    organization_name: str = Field(..., min_length=1, max_length=200, description="Organization name")
    organization_address: Optional[str] = Field(None, description="Organization address")
    organization_phone: Optional[str] = Field(None, description="Organization phone")
    organization_email: Optional[str] = Field(None, description="Organization email")
    donor_name: str = Field(..., min_length=1, max_length=200, description="Donor name")
    donor_address: Optional[str] = Field(None, description="Donor address")
    donor_city: Optional[str] = Field(None, description="Donor city")
    donor_state_province: Optional[str] = Field(None, description="Donor state/province")
    donor_postal_code: Optional[str] = Field(None, description="Donor postal code")
    donor_country: str = Field("US", description="Donor country code")
    tax_id: Optional[str] = Field(None, description="Donor tax ID")
    is_business: bool = Field(False, description="Whether this is a business donation")
    business_name: Optional[str] = Field(None, description="Business name")
    business_tax_id: Optional[str] = Field(None, description="Business tax ID")
    delivery_method: str = Field("email", description="Delivery method")
    notes: Optional[str] = Field(None, description="Additional notes")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")

    @field_validator('delivery_method')
    def validate_delivery_method(cls, v):
        allowed_methods = ['email', 'print', 'both']
        if v not in allowed_methods:
            raise ValueError(f'Delivery method must be one of: {allowed_methods}')
        return v

class TaxReceiptResponse(BaseModel):
    id: int = Field(..., description="Receipt ID")
    receipt_number: str = Field(..., description="Receipt number")
    receipt_year: int = Field(..., description="Tax year")
    status: TaxReceiptStatus = Field(..., description="Receipt status")
    organization_name: str = Field(..., description="Organization name")
    organization_address: Optional[str] = Field(None, description="Organization address")
    organization_phone: Optional[str] = Field(None, description="Organization phone")
    organization_email: Optional[str] = Field(None, description="Organization email")
    donor_id: int = Field(..., description="Donor user ID")
    donor_name: str = Field(..., description="Donor name")
    donor_address: Optional[str] = Field(None, description="Donor address")
    donor_city: Optional[str] = Field(None, description="Donor city")
    donor_state_province: Optional[str] = Field(None, description="Donor state/province")
    donor_postal_code: Optional[str] = Field(None, description="Donor postal code")
    donor_country: str = Field(..., description="Donor country code")
    tax_id: Optional[str] = Field(None, description="Donor tax ID")
    is_business: bool = Field(False, description="Whether this is a business donation")
    business_name: Optional[str] = Field(None, description="Business name")
    business_tax_id: Optional[str] = Field(None, description="Business tax ID")
    total_amount: Decimal = Field(..., description="Total donation amount")
    currency: str = Field(..., description="Currency code")
    tax_deductible_amount: Decimal = Field(..., description="Tax deductible amount")
    receipt_date: datetime = Field(..., description="Receipt date")
    generated_by: int = Field(..., description="User who generated the receipt")
    generated_at: datetime = Field(..., description="Generation timestamp")
    sent_at: Optional[datetime] = Field(None, description="Sent timestamp")
    delivered_at: Optional[datetime] = Field(None, description="Delivery timestamp")
    delivery_method: str = Field(..., description="Delivery method")
    file_path: Optional[str] = Field(None, description="Receipt file path")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    file_hash: Optional[str] = Field(None, description="File SHA-256 hash")
    signature_name: Optional[str] = Field(None, description="Signature name")
    signature_title: Optional[str] = Field(None, description="Signature title")
    signature_date: Optional[datetime] = Field(None, description="Signature date")
    notes: Optional[str] = Field(None, description="Additional notes")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    tenant_id: int = Field(..., description="Tenant ID")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

# Analytics Schemas
class DonationAnalytics(BaseModel):
    total_donations: int = Field(0, description="Total number of donations")
    total_amount: Decimal = Field(0, description="Total donation amount")
    tax_deductible_amount: Decimal = Field(0, description="Tax deductible amount")
    average_donation: Decimal = Field(0, description="Average donation amount")
    largest_donation: Decimal = Field(0, description="Largest donation amount")
    smallest_donation: Decimal = Field(0, description="Smallest donation amount")
    unique_donors: int = Field(0, description="Number of unique donors")
    new_donors: int = Field(0, description="Number of new donors")
    returning_donors: int = Field(0, description="Number of returning donors")
    recurring_donors: int = Field(0, description="Number of recurring donors")
    currency: str = Field("USD", description="Currency code")
    growth_rate: float = Field(0, description="Growth rate percentage")
    retention_rate: float = Field(0, description="Donor retention rate")

class CategoryAnalytics(BaseModel):
    category_id: int = Field(..., description="Category ID")
    category_name: str = Field(..., description="Category name")
    donation_count: int = Field(0, description="Number of donations")
    total_amount: Decimal = Field(0, description="Total amount")
    tax_deductible_amount: Decimal = Field(0, description="Tax deductible amount")
    average_donation: Decimal = Field(0, description="Average donation amount")
    percentage: float = Field(0, description="Percentage of total donations")

class CampaignAnalytics(BaseModel):
    campaign_id: int = Field(..., description="Campaign ID")
    campaign_name: str = Field(..., description="Campaign name")
    donation_count: int = Field(0, description="Number of donations")
    total_amount: Decimal = Field(0, description="Total amount raised")
    goal_amount: Optional[Decimal] = Field(None, description="Goal amount")
    progress_percentage: float = Field(0, description="Progress percentage")
    days_remaining: Optional[int] = Field(None, description="Days remaining in campaign")
    is_active: bool = Field(True, description="Whether campaign is active")
    featured: bool = Field(False, description="Whether campaign is featured")

class GatewayAnalytics(BaseModel):
    gateway: str = Field(..., description="Payment gateway name")
    total_transactions: int = Field(0, description="Total number of transactions")
    total_amount: Decimal = Field(0, description="Total transaction amount")
    successful_transactions: int = Field(0, description="Number of successful transactions")
    failed_transactions: int = Field(0, description="Number of failed transactions")
    success_rate: float = Field(0, description="Success rate percentage")
    average_transaction_amount: Decimal = Field(0, description="Average transaction amount")
    total_fees: Decimal = Field(0, description="Total gateway fees")
    net_amount: Decimal = Field(0, description="Net amount after fees")

# Filter Schemas
class ReportFilters(BaseModel):
    report_type: Optional[ReportType] = Field(None, description="Filter by report type")
    status: Optional[ReportStatus] = Field(None, description="Filter by status")
    format: Optional[ReportFormat] = Field(None, description="Filter by format")
    generated_by: Optional[int] = Field(None, description="Filter by generator")
    date_from: Optional[date] = Field(None, description="Filter from generation date")
    date_to: Optional[date] = Field(None, description="Filter to generation date")
    is_public: Optional[bool] = Field(None, description="Filter by public status")
    access_level: Optional[str] = Field(None, description="Filter by access level")

class TaxReceiptFilters(BaseModel):
    donor_id: Optional[int] = Field(None, description="Filter by donor")
    receipt_year: Optional[int] = Field(None, description="Filter by tax year")
    status: Optional[TaxReceiptStatus] = Field(None, description="Filter by status")
    generated_by: Optional[int] = Field(None, description="Filter by generator")
    date_from: Optional[date] = Field(None, description="Filter from generation date")
    date_to: Optional[date] = Field(None, description="Filter to generation date")
    delivery_method: Optional[str] = Field(None, description="Filter by delivery method")
    is_business: Optional[bool] = Field(None, description="Filter by business status")

# List Response Schemas
class FinancialReportListResponse(BaseModel):
    reports: List[FinancialReportResponse]
    total: int = Field(..., description="Total number of reports")
    page: int = Field(1, description="Current page")
    size: int = Field(20, description="Page size")

class TaxReceiptListResponse(BaseModel):
    receipts: List[TaxReceiptResponse]
    total: int = Field(..., description="Total number of receipts")
    page: int = Field(1, description="Current page")
    size: int = Field(20, description="Page size")
    total_amount: Decimal = Field(0, description="Total amount of all receipts")

# Analytics Response Schema
class FinancialAnalyticsResponse(BaseModel):
    donation_analytics: DonationAnalytics = Field(..., description="Donation analytics")
    category_analytics: List[CategoryAnalytics] = Field([], description="Category analytics")
    campaign_analytics: List[CampaignAnalytics] = Field([], description="Campaign analytics")
    gateway_analytics: List[GatewayAnalytics] = Field([], description="Gateway analytics")
    monthly_trends: Dict[str, Decimal] = Field({}, description="Monthly giving trends")
    geographic_breakdown: Dict[str, Dict[str, Any]] = Field({}, description="Geographic breakdown")
    donor_trends: Dict[str, Any] = Field({}, description="Donor trends data")
    generated_at: datetime = Field(..., description="Analytics generation timestamp")