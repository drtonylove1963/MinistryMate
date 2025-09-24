from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, field_validator, model_validator
from decimal import Decimal

from app.models.donation import DonationStatus, DonationType

# Base schemas
class DonationCategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    is_tax_deductible: bool = Field(True, description="Whether donations are tax deductible")
    is_active: bool = Field(True, description="Whether category is active")
    sort_order: int = Field(0, description="Display order")

class DonationCategoryCreate(DonationCategoryBase):
    pass

class DonationCategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    is_tax_deductible: Optional[bool] = Field(None, description="Whether donations are tax deductible")
    is_active: Optional[bool] = Field(None, description="Whether category is active")
    sort_order: Optional[int] = Field(None, description="Display order")

class DonationCategoryResponse(DonationCategoryBase):
    id: int = Field(..., description="Category ID")
    tenant_id: int = Field(..., description="Tenant ID")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

class DonationCampaignBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200, description="Campaign name")
    description: Optional[str] = Field(None, description="Campaign description")
    goal_amount: Optional[Decimal] = Field(None, ge=0, description="Campaign goal amount")
    current_amount: Decimal = Field(0, ge=0, description="Current amount raised")
    start_date: Optional[date] = Field(None, description="Campaign start date")
    end_date: Optional[date] = Field(None, description="Campaign end date")
    is_active: bool = Field(True, description="Whether campaign is active")
    featured: bool = Field(False, description="Whether campaign is featured")
    banner_image_url: Optional[str] = Field(None, description="Banner image URL")
    campaign_url: Optional[str] = Field(None, description="Campaign URL")

    @field_validator('end_date')
    def validate_end_date(cls, v, values):
        if v and 'start_date' in values and values['start_date']:
            if v < values['start_date']:
                raise ValueError('End date must be after start date')
        return v

    @field_validator('current_amount')
    def validate_current_amount(cls, v, values):
        if 'goal_amount' in values and values['goal_amount']:
            if v > values['goal_amount']:
                raise ValueError('Current amount cannot exceed goal amount')
        return v

class DonationCampaignCreate(DonationCampaignBase):
    pass

class DonationCampaignUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="Campaign name")
    description: Optional[str] = Field(None, description="Campaign description")
    goal_amount: Optional[Decimal] = Field(None, ge=0, description="Campaign goal amount")
    current_amount: Optional[Decimal] = Field(None, ge=0, description="Current amount raised")
    start_date: Optional[date] = Field(None, description="Campaign start date")
    end_date: Optional[date] = Field(None, description="Campaign end date")
    is_active: Optional[bool] = Field(None, description="Whether campaign is active")
    featured: Optional[bool] = Field(None, description="Whether campaign is featured")
    banner_image_url: Optional[str] = Field(None, description="Banner image URL")
    campaign_url: Optional[str] = Field(None, description="Campaign URL")

class DonationCampaignResponse(DonationCampaignBase):
    id: int = Field(..., description="Campaign ID")
    tenant_id: int = Field(..., description="Tenant ID")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    @property
    def progress_percentage(self) -> float:
        """Calculate progress percentage based on current and goal amounts"""
        if self.goal_amount and self.goal_amount > 0:
            progress = (self.current_amount / self.goal_amount) * 100
            # Cap at 100% to handle cases where current might exceed goal
            return min(float(progress), 100.0)
        return 0.0

    class Config:
        from_attributes = True

class DonationBase(BaseModel):
    amount: Decimal = Field(..., gt=0, description="Donation amount")
    currency: str = Field("USD", min_length=3, max_length=3, description="Currency code")
    donation_type: DonationType = Field(DonationType.ONE_TIME, description="Donation type")
    category_id: Optional[int] = Field(None, description="Category ID")
    campaign_id: Optional[int] = Field(None, description="Campaign ID")
    is_anonymous: bool = Field(False, description="Whether donation is anonymous")
    is_tax_deductible: bool = Field(True, description="Whether donation is tax deductible")
    notes: Optional[str] = Field(None, description="Donation notes")
    dedication: Optional[str] = Field(None, description="Dedication message")

    @field_validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Donation amount must be greater than 0')
        if v > 1000000:  # $1,000,000 limit
            raise ValueError('Donation amount cannot exceed $1,000,000')
        return v

class DonationCreate(DonationBase):
    donor_id: int = Field(..., description="Donor user ID")
    donor_name: Optional[str] = Field(None, description="Donor name (for anonymous)")
    donor_email: Optional[str] = Field(None, description="Donor email (for anonymous)")
    payment_method_id: Optional[int] = Field(None, description="Payment method ID")

    @model_validator(mode='after')
    def validate_anonymous_donation(self):
        """Validate anonymous donation rules"""
        if self.is_anonymous:
            # For anonymous donations, donor_name and donor_email should be None or empty
            if self.donor_name:
                self.donor_name = None
            if self.donor_email:
                self.donor_email = None
        return self

class DonationUpdate(BaseModel):
    status: Optional[DonationStatus] = Field(None, description="Donation status")
    category_id: Optional[int] = Field(None, description="Category ID")
    campaign_id: Optional[int] = Field(None, description="Campaign ID")
    notes: Optional[str] = Field(None, description="Donation notes")
    dedication: Optional[str] = Field(None, description="Dedication message")

class DonationResponse(DonationBase):
    id: int = Field(..., description="Donation ID")
    tenant_id: int = Field(..., description="Tenant ID")
    donor_id: int = Field(..., description="Donor user ID")
    donor_name: Optional[str] = Field(None, description="Donor name")
    donor_email: Optional[str] = Field(None, description="Donor email")
    status: DonationStatus = Field(..., description="Donation status")
    payment_method_id: Optional[int] = Field(None, description="Payment method ID")
    payment_transaction_id: Optional[int] = Field(None, description="Payment transaction ID")
    payment_gateway: Optional[str] = Field(None, description="Payment gateway")
    payment_gateway_id: Optional[str] = Field(None, description="Gateway transaction ID")
    tax_receipt_generated: bool = Field(False, description="Whether tax receipt generated")
    tax_receipt_id: Optional[int] = Field(None, description="Tax receipt ID")
    recurring_donation_id: Optional[int] = Field(None, description="Recurring donation ID")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    @model_validator(mode='after')
    def mask_anonymous_donor_info(self):
        """Mask donor information for anonymous donations"""
        if self.is_anonymous:
            # Mask donor information for anonymous donations
            self.donor_name = "Anonymous"
            self.donor_email = None
        return self

    class Config:
        from_attributes = True

class RecurringDonationBase(BaseModel):
    amount: Decimal = Field(..., gt=0, description="Monthly donation amount")
    currency: str = Field("USD", min_length=3, max_length=3, description="Currency code")
    frequency: str = Field(..., description="Frequency (weekly, monthly, etc.)")
    interval_count: int = Field(1, ge=1, le=12, description="Number of units between donations")
    start_date: date = Field(..., description="Start date")
    end_date: Optional[date] = Field(None, description="End date (optional)")
    category_id: Optional[int] = Field(None, description="Category ID")
    campaign_id: Optional[int] = Field(None, description="Campaign ID")

    @field_validator('frequency')
    def validate_frequency(cls, v):
        allowed_frequencies = ['daily', 'weekly', 'bi-weekly', 'monthly', 'quarterly', 'yearly']
        if v not in allowed_frequencies:
            raise ValueError(f'Frequency must be one of: {allowed_frequencies}')
        return v

    @field_validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Recurring donation amount must be greater than 0')
        if v > 50000:  # $50,000 monthly limit
            raise ValueError('Monthly donation amount cannot exceed $50,000')
        return v

class RecurringDonationCreate(RecurringDonationBase):
    donor_id: int = Field(..., description="Donor user ID")
    payment_method_id: int = Field(..., description="Payment method ID")

class RecurringDonationUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, description="Monthly donation amount")
    frequency: Optional[str] = Field(None, description="Frequency")
    is_active: Optional[bool] = Field(None, description="Whether recurring donation is active")
    end_date: Optional[date] = Field(None, description="End date (optional)")
    category_id: Optional[int] = Field(None, description="Category ID")
    campaign_id: Optional[int] = Field(None, description="Campaign ID")

class RecurringDonationResponse(RecurringDonationBase):
    id: int = Field(..., description="Recurring donation ID")
    tenant_id: int = Field(..., description="Tenant ID")
    donor_id: int = Field(..., description="Donor user ID")
    payment_method_id: int = Field(..., description="Payment method ID")
    payment_gateway: str = Field(..., description="Payment gateway")
    subscription_id: Optional[str] = Field(None, description="Gateway subscription ID")
    status: DonationStatus = Field(..., description="Recurring donation status")
    next_donation_date: Optional[date] = Field(None, description="Next donation date")
    last_donation_date: Optional[date] = Field(None, description="Last donation date")
    is_active: bool = Field(..., description="Whether recurring donation is active")
    retry_count: int = Field(0, description="Number of retry attempts")
    max_retries: int = Field(3, description="Maximum retry attempts")
    created_at: datetime = Field(..., description="Created timestamp")
    updated_at: datetime = Field(..., description="Updated timestamp")

    class Config:
        from_attributes = True

# List and filter schemas
class DonationListFilter(BaseModel):
    status: Optional[DonationStatus] = Field(None, description="Filter by status")
    donation_type: Optional[DonationType] = Field(None, description="Filter by donation type")
    category_id: Optional[int] = Field(None, description="Filter by category")
    campaign_id: Optional[int] = Field(None, description="Filter by campaign")
    donor_id: Optional[int] = Field(None, description="Filter by donor")
    date_from: Optional[date] = Field(None, description="Filter from date")
    date_to: Optional[date] = Field(None, description="Filter to date")
    min_amount: Optional[Decimal] = Field(None, ge=0, description="Minimum amount")
    max_amount: Optional[Decimal] = Field(None, ge=0, description="Maximum amount")
    currency: Optional[str] = Field(None, min_length=3, max_length=3, description="Currency code")
    is_tax_deductible: Optional[bool] = Field(None, description="Filter by tax deductible status")

class DonationListResponse(BaseModel):
    donations: List[DonationResponse]
    total: int = Field(..., description="Total number of donations")
    page: int = Field(1, description="Current page")
    size: int = Field(20, description="Page size")
    total_amount: Decimal = Field(0, description="Total donation amount")
    currency: str = Field("USD", description="Currency")

# Analytics schemas
class DonationAnalytics(BaseModel):
    total_donations: int = Field(0, description="Total number of donations")
    total_amount: Decimal = Field(0, description="Total donation amount")
    average_donation: Decimal = Field(0, description="Average donation amount")
    largest_donation: Decimal = Field(0, description="Largest donation amount")
    smallest_donation: Decimal = Field(0, description="Smallest donation amount")
    unique_donors: int = Field(0, description="Number of unique donors")
    recurring_donors: int = Field(0, description="Number of recurring donors")
    new_donors: int = Field(0, description="Number of new donors")
    returning_donors: int = Field(0, description="Number of returning donors")
    currency: str = Field("USD", description="Currency")

class CategoryAnalytics(BaseModel):
    category_id: int = Field(..., description="Category ID")
    category_name: str = Field(..., description="Category name")
    donation_count: int = Field(0, description="Number of donations")
    total_amount: Decimal = Field(0, description="Total amount")
    percentage: float = Field(0, description="Percentage of total")

class CampaignAnalytics(BaseModel):
    campaign_id: int = Field(..., description="Campaign ID")
    campaign_name: str = Field(..., description="Campaign name")
    donation_count: int = Field(0, description="Number of donations")
    total_amount: Decimal = Field(0, description="Total amount raised")
    goal_amount: Optional[Decimal] = Field(None, description="Goal amount")
    progress_percentage: float = Field(0, description="Progress percentage")
    days_remaining: Optional[int] = Field(None, description="Days remaining in campaign")

class DonorAnalytics(BaseModel):
    donor_id: int = Field(..., description="Donor ID")
    donor_name: str = Field(..., description="Donor name")
    total_donations: int = Field(0, description="Total donations")
    total_amount: Decimal = Field(0, description="Total amount donated")
    average_donation: Decimal = Field(0, description="Average donation amount")
    first_donation_date: Optional[datetime] = Field(None, description="First donation date")
    last_donation_date: Optional[datetime] = Field(None, description="Last donation date")
    donor_tier: str = Field("bronze", description="Donor tier")
    is_recurring: bool = Field(False, description="Has recurring donations")