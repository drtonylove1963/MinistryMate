from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator, EmailStr
from decimal import Decimal

# Base schemas for donor preferences
class DonorPreferencesBase(BaseModel):
    email_receipts: bool = Field(True, description="Send email receipts")
    email_updates: bool = Field(True, description="Send email updates")
    email_newsletter: bool = Field(False, description="Send newsletter emails")
    sms_notifications: bool = Field(False, description="Send SMS notifications")
    sms_marketing: bool = Field(False, description="Send SMS marketing")
    anonymous_giving: bool = Field(False, description="Default to anonymous giving")
    public_recognition: bool = Field(True, description="Allow public recognition")
    tax_receipt_opt_in: bool = Field(True, description="Opt into tax receipts")
    communication_frequency: str = Field("monthly", description="Communication frequency")
    preferred_communication: str = Field("email", description="Preferred communication channel")
    notification_threshold: Optional[Decimal] = Field(None, ge=0, description="Minimum donation amount for notifications")

    @field_validator('communication_frequency')
    def validate_frequency(cls, v):
        allowed_frequencies = ['weekly', 'monthly', 'quarterly', 'never']
        if v not in allowed_frequencies:
            raise ValueError(f'Communication frequency must be one of: {allowed_frequencies}')
        return v

    @field_validator('preferred_communication')
    def validate_communication(cls, v):
        allowed_channels = ['email', 'sms', 'both']
        if v not in allowed_channels:
            raise ValueError(f'Preferred communication must be one of: {allowed_channels}')
        return v

class DonorPreferencesCreate(DonorPreferencesBase):
    user_id: int = Field(..., description="User ID")
    preferred_categories: Optional[List[int]] = Field([], description="Preferred category IDs")

class DonorPreferencesUpdate(BaseModel):
    email_receipts: Optional[bool] = Field(None, description="Send email receipts")
    email_updates: Optional[bool] = Field(None, description="Send email updates")
    email_newsletter: Optional[bool] = Field(None, description="Send newsletter emails")
    sms_notifications: Optional[bool] = Field(None, description="Send SMS notifications")
    sms_marketing: Optional[bool] = Field(None, description="Send SMS marketing")
    anonymous_giving: Optional[bool] = Field(None, description="Default to anonymous giving")
    public_recognition: Optional[bool] = Field(None, description="Allow public recognition")
    tax_receipt_opt_in: Optional[bool] = Field(None, description="Opt into tax receipts")
    communication_frequency: Optional[str] = Field(None, description="Communication frequency")
    preferred_communication: Optional[str] = Field(None, description="Preferred communication channel")
    notification_threshold: Optional[Decimal] = Field(None, ge=0, description="Minimum donation amount for notifications")
    preferred_categories: Optional[List[int]] = Field(None, description="Preferred category IDs")

class DonorPreferencesResponse(DonorPreferencesBase):
    id: int = Field(..., description="Preferences ID")
    user_id: int = Field(..., description="User ID")
    tenant_id: int = Field(..., description="Tenant ID")
    preferred_categories: Optional[List[int]] = Field([], description="Preferred category IDs")
    last_updated: datetime = Field(..., description="Last updated timestamp")

    class Config:
        from_attributes = True

# Tax information schemas
class DonorTaxInformationBase(BaseModel):
    tax_id: Optional[str] = Field(None, description="Tax identification number")
    tax_country: str = Field("US", description="Tax country code")
    address_line1: Optional[str] = Field(None, description="Address line 1")
    address_line2: Optional[str] = Field(None, description="Address line 2")
    city: Optional[str] = Field(None, description="City")
    state_province: Optional[str] = Field(None, description="State/Province")
    postal_code: Optional[str] = Field(None, description="Postal code")
    country: str = Field("US", description="Country code")
    receipt_type: str = Field("electronic", description="Receipt type")
    receipt_frequency: str = Field("individual", description="Receipt frequency")
    tax_year_end: str = Field("12-31", description="Tax year end date (MM-DD)")
    requires_annual_summary: bool = Field(True, description="Requires annual summary")
    business_name: Optional[str] = Field(None, description="Business name")
    business_tax_id: Optional[str] = Field(None, description="Business tax ID")
    is_business_account: bool = Field(False, description="Is business account")

    @field_validator('tax_country')
    def validate_tax_country(cls, v):
        # Basic validation for country codes
        if len(v) != 2:
            raise ValueError('Tax country must be a 2-letter code')
        return v.upper()

    @field_validator('receipt_type')
    def validate_receipt_type(cls, v):
        allowed_types = ['electronic', 'paper', 'both']
        if v not in allowed_types:
            raise ValueError(f'Receipt type must be one of: {allowed_types}')
        return v

    @field_validator('receipt_frequency')
    def validate_receipt_frequency(cls, v):
        allowed_frequencies = ['individual', 'annual', 'both']
        if v not in allowed_frequencies:
            raise ValueError(f'Receipt frequency must be one of: {allowed_frequencies}')
        return v

    @field_validator('tax_year_end')
    def validate_tax_year_end(cls, v):
        # Validate MM-DD format
        try:
            month, day = map(int, v.split('-'))
            if not (1 <= month <= 12 and 1 <= day <= 31):
                raise ValueError('Invalid date format')
        except:
            raise ValueError('Tax year end must be in MM-DD format')
        return v

class DonorTaxInformationCreate(DonorTaxInformationBase):
    user_id: int = Field(..., description="User ID")

class DonorTaxInformationUpdate(BaseModel):
    tax_id: Optional[str] = Field(None, description="Tax identification number")
    tax_country: Optional[str] = Field(None, description="Tax country code")
    address_line1: Optional[str] = Field(None, description="Address line 1")
    address_line2: Optional[str] = Field(None, description="Address line 2")
    city: Optional[str] = Field(None, description="City")
    state_province: Optional[str] = Field(None, description="State/Province")
    postal_code: Optional[str] = Field(None, description="Postal code")
    country: Optional[str] = Field(None, description="Country code")
    receipt_type: Optional[str] = Field(None, description="Receipt type")
    receipt_frequency: Optional[str] = Field(None, description="Receipt frequency")
    tax_year_end: Optional[str] = Field(None, description="Tax year end date (MM-DD)")
    requires_annual_summary: Optional[bool] = Field(None, description="Requires annual summary")
    business_name: Optional[str] = Field(None, description="Business name")
    business_tax_id: Optional[str] = Field(None, description="Business tax ID")
    is_business_account: Optional[bool] = Field(None, description="Is business account")

class DonorTaxInformationResponse(DonorTaxInformationBase):
    id: int = Field(..., description="Tax information ID")
    user_id: int = Field(..., description="User ID")
    tenant_id: int = Field(..., description="Tenant ID")
    last_updated: datetime = Field(..., description="Last updated timestamp")
    verified: bool = Field(False, description="Whether information is verified")

    class Config:
        from_attributes = True

# Donor profile schemas
class DonorProfileBase(BaseModel):
    total_donations: Decimal = Field(0, ge=0, description="Total donations")
    tax_deductible_amount: Decimal = Field(0, ge=0, description="Tax deductible amount")
    donation_count: int = Field(0, ge=0, description="Number of donations")
    first_donation_date: Optional[datetime] = Field(None, description="First donation date")
    last_donation_date: Optional[datetime] = Field(None, description="Last donation date")
    average_donation: Decimal = Field(0, ge=0, description="Average donation amount")
    largest_donation: Decimal = Field(0, ge=0, description="Largest donation amount")
    preferred_donation_type: Optional[str] = Field(None, description="Preferred donation type")
    preferred_category: Optional[str] = Field(None, description="Preferred category name")
    has_recurring_donations: bool = Field(False, description="Has recurring donations")
    active_recurring_count: int = Field(0, ge=0, description="Active recurring donations")
    total_recurring_amount: Decimal = Field(0, ge=0, description="Total recurring amount")
    engagement_score: int = Field(0, ge=0, le=100, description="Engagement score (0-100)")
    donor_tier: str = Field("bronze", description="Donor tier")
    last_receipt_sent: Optional[datetime] = Field(None, description="Last receipt sent")
    receipt_count: int = Field(0, ge=0, description="Number of receipts")
    last_communication: Optional[datetime] = Field(None, description="Last communication")
    lifetime_value: Decimal = Field(0, ge=0, description="Lifetime value")

    @field_validator('donor_tier')
    def validate_donor_tier(cls, v):
        allowed_tiers = ['bronze', 'silver', 'gold', 'platinum']
        if v not in allowed_tiers:
            raise ValueError(f'Donor tier must be one of: {allowed_tiers}')
        return v

    @field_validator('engagement_score')
    def validate_engagement_score(cls, v):
        if not (0 <= v <= 100):
            raise ValueError('Engagement score must be between 0 and 100')
        return v

class DonorProfileCreate(DonorProfileBase):
    user_id: int = Field(..., description="User ID")

class DonorProfileUpdate(BaseModel):
    total_donations: Optional[Decimal] = Field(None, ge=0, description="Total donations")
    tax_deductible_amount: Optional[Decimal] = Field(None, ge=0, description="Tax deductible amount")
    donation_count: Optional[int] = Field(None, ge=0, description="Number of donations")
    first_donation_date: Optional[datetime] = Field(None, description="First donation date")
    last_donation_date: Optional[datetime] = Field(None, description="Last donation date")
    average_donation: Optional[Decimal] = Field(None, ge=0, description="Average donation amount")
    largest_donation: Optional[Decimal] = Field(None, ge=0, description="Largest donation amount")
    preferred_donation_type: Optional[str] = Field(None, description="Preferred donation type")
    preferred_category: Optional[str] = Field(None, description="Preferred category name")
    has_recurring_donations: Optional[bool] = Field(None, description="Has recurring donations")
    active_recurring_count: Optional[int] = Field(None, ge=0, description="Active recurring donations")
    total_recurring_amount: Optional[Decimal] = Field(None, ge=0, description="Total recurring amount")
    engagement_score: Optional[int] = Field(None, ge=0, le=100, description="Engagement score (0-100)")
    donor_tier: Optional[str] = Field(None, description="Donor tier")
    last_receipt_sent: Optional[datetime] = Field(None, description="Last receipt sent")
    receipt_count: Optional[int] = Field(None, ge=0, description="Number of receipts")
    last_communication: Optional[datetime] = Field(None, description="Last communication")
    lifetime_value: Optional[Decimal] = Field(None, ge=0, description="Lifetime value")

class DonorProfileResponse(DonorProfileBase):
    id: int = Field(..., description="Profile ID")
    user_id: int = Field(..., description="User ID")
    tenant_id: int = Field(..., description="Tenant ID")
    last_calculated: datetime = Field(..., description="Last calculated timestamp")

    class Config:
        from_attributes = True

# Combined donor schemas
class DonorSummary(BaseModel):
    user_id: int = Field(..., description="User ID")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    email: str = Field(..., description="Email")
    total_donations: Decimal = Field(0, ge=0, description="Total donations")
    donation_count: int = Field(0, ge=0, description="Number of donations")
    average_donation: Decimal = Field(0, ge=0, description="Average donation amount")
    first_donation_date: Optional[datetime] = Field(None, description="First donation date")
    last_donation_date: Optional[datetime] = Field(None, description="Last donation date")
    donor_tier: str = Field("bronze", description="Donor tier")
    has_recurring_donations: bool = Field(False, description="Has recurring donations")
    is_active: bool = Field(True, description="Is active donor")

class DonorProfileComplete(BaseModel):
    user_id: int = Field(..., description="User ID")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    email: str = Field(..., description="Email")
    phone: Optional[str] = Field(None, description="Phone")
    is_active: bool = Field(True, description="Is active")

    # Profile information
    profile: Optional[DonorProfileResponse] = Field(None, description="Donor profile")
    preferences: Optional[DonorPreferencesResponse] = Field(None, description="Donor preferences")
    tax_info: Optional[DonorTaxInformationResponse] = Field(None, description="Tax information")

    class Config:
        from_attributes = True

# List and filter schemas
class DonorListFilter(BaseModel):
    donor_tier: Optional[str] = Field(None, description="Filter by donor tier")
    has_recurring: Optional[bool] = Field(None, description="Filter by recurring donations")
    min_donations: Optional[int] = Field(None, ge=0, description="Minimum number of donations")
    max_donations: Optional[int] = Field(None, ge=0, description="Maximum number of donations")
    min_amount: Optional[Decimal] = Field(None, ge=0, description="Minimum total amount")
    max_amount: Optional[Decimal] = Field(None, ge=0, description="Maximum total amount")
    date_from: Optional[date] = Field(None, description="Filter from date")
    date_to: Optional[date] = Field(None, description="Filter to date")
    engagement_score_min: Optional[int] = Field(None, ge=0, le=100, description="Minimum engagement score")
    engagement_score_max: Optional[int] = Field(None, ge=0, le=100, description="Maximum engagement score")
    is_active: Optional[bool] = Field(None, description="Filter by active status")
    search: Optional[str] = Field(None, description="Search by name or email")

class DonorListResponse(BaseModel):
    donors: List[DonorSummary]
    total: int = Field(..., description="Total number of donors")
    page: int = Field(1, description="Current page")
    size: int = Field(20, description="Page size")
    total_amount: Decimal = Field(0, description="Total donations amount")
    average_donation: Decimal = Field(0, description="Average donation amount")

# Analytics schemas
class DonorAnalyticsResponse(BaseModel):
    total_donors: int = Field(0, description="Total number of donors")
    active_donors: int = Field(0, description="Number of active donors")
    new_donors_this_month: int = Field(0, description="New donors this month")
    returning_donors_this_month: int = Field(0, description="Returning donors this month")
    donor_retention_rate: float = Field(0, description="Donor retention rate")
    average_lifetime_value: Decimal = Field(0, description="Average lifetime value")
    donor_tier_breakdown: Dict[str, int] = Field({}, description="Donor tier breakdown")
    giving_frequency_breakdown: Dict[str, int] = Field({}, description="Giving frequency breakdown")
    top_donors: List[DonorSummary] = Field([], description="Top donors")
    monthly_trends: Dict[str, Decimal] = Field({}, description="Monthly giving trends")

class DonorEngagementMetrics(BaseModel):
    engagement_score_distribution: Dict[str, int] = Field({}, description="Engagement score distribution")
    communication_preferences: Dict[str, int] = Field({}, description="Communication preferences")
    preferred_categories: List[Dict[str, Any]] = Field([], description="Preferred categories")
    geographic_distribution: Dict[str, int] = Field({}, description="Geographic distribution")
    donation_patterns: Dict[str, Any] = Field({}, description="Donation patterns")