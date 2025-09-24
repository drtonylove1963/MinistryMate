from typing import List, Optional, Dict, Any
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.database import get_db, get_current_tenant_id
from app.core.security import get_current_user
from app.models.user import User
from app.models.donation import Donation, DonationCategory, DonationCampaign, RecurringDonation, DonationStatus, DonationType
from app.schemas.donation import (
    DonationCreate, DonationUpdate, DonationResponse, DonationListResponse,
    RecurringDonationCreate, RecurringDonationUpdate, RecurringDonationResponse,
    DonationCategoryResponse, DonationCampaignResponse,
    DonationListFilter, DonationAnalytics, CategoryAnalytics, CampaignAnalytics,
    DonorAnalytics
)
from app.crud.donation import (
    donation_crud, recurring_donation_crud, donation_category_crud, donation_campaign_crud
)
from app.crud.donor import donor_profile_crud

router = APIRouter()

# Donation Endpoints
@router.post("/", response_model=DonationResponse, status_code=status.HTTP_201_CREATED)
def create_donation(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    donation_in: DonationCreate
):
    """
    Create a new donation.
    """
    # Validate donor exists and belongs to tenant
    # Note: Add validation for donor ownership in real implementation

    donation = donation_crud.create_with_donor(
        db=db, obj_in=donation_in, donor_id=donation_in.donor_id
    )

    # Update donor profile
    donor_profile_crud.update_from_donations(db, user_id=donation_in.donor_id)

    return donation

@router.get("/{donation_id}", response_model=DonationResponse)
def get_donation(
    donation_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific donation.
    """
    donation = donation_crud.get(db, id=donation_id)
    if not donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )

    if donation.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return donation

@router.put("/{donation_id}", response_model=DonationResponse)
def update_donation(
    donation_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    donation_in: DonationUpdate
):
    """
    Update a donation.
    """
    donation = donation_crud.get(db, id=donation_id)
    if not donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )

    if donation.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    donation = donation_crud.update(db, db_obj=donation, obj_in=donation_in)

    # Update donor profile if status changed
    if donation_in.status:
        donor_profile_crud.update_from_donations(db, user_id=donation.donor_id)

    return donation

@router.get("/", response_model=DonationListResponse)
def list_donations(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None, description="Filter by status"),
    donation_type: Optional[str] = Query(None, description="Filter by donation type"),
    category_id: Optional[int] = Query(None, description="Filter by category"),
    campaign_id: Optional[int] = Query(None, description="Filter by campaign"),
    donor_id: Optional[int] = Query(None, description="Filter by donor"),
    date_from: Optional[date] = Query(None, description="Filter from date"),
    date_to: Optional[date] = Query(None, description="Filter to date"),
    min_amount: Optional[float] = Query(None, ge=0, description="Minimum amount"),
    max_amount: Optional[float] = Query(None, ge=0, description="Maximum amount"),
    currency: Optional[str] = Query(None, description="Currency code"),
    is_tax_deductible: Optional[bool] = Query(None, description="Filter by tax deductible"),
    is_anonymous: Optional[bool] = Query(None, description="Filter by anonymous")
):
    """
    List donations with filtering.
    """
    # Parse enum values
    status_enum = None
    if status:
        try:
            status_enum = DonationStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status}"
            )

    donation_type_enum = None
    if donation_type:
        try:
            donation_type_enum = DonationType(donation_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid donation type: {donation_type}"
            )

    donations, total = donation_crud.get_with_filters(
        db=db,
        tenant_id=tenant_id,
        skip=skip,
        limit=limit,
        status=status_enum,
        donation_type=donation_type_enum,
        category_id=category_id,
        campaign_id=campaign_id,
        donor_id=donor_id,
        date_from=date_from,
        date_to=date_to,
        min_amount=min_amount,
        max_amount=max_amount,
        currency=currency,
        is_tax_deductible=is_tax_deductible,
        is_anonymous=is_anonymous
    )

    total_amount = sum(d.amount for d in donations)

    return DonationListResponse(
        donations=donations,
        total=total,
        page=skip // limit + 1,
        size=limit,
        total_amount=total_amount,
        currency=donations[0].currency if donations else "USD"
    )

# Recurring Donation Endpoints
@router.post("/recurring", response_model=RecurringDonationResponse, status_code=status.HTTP_201_CREATED)
def create_recurring_donation(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    recurring_donation_in: RecurringDonationCreate
):
    """
    Create a new recurring donation.
    """
    recurring_donation = recurring_donation_crud.create_with_donor(
        db=db, obj_in=recurring_donation_in, donor_id=recurring_donation_in.donor_id
    )

    return recurring_donation

@router.get("/recurring/{recurring_donation_id}", response_model=RecurringDonationResponse)
def get_recurring_donation(
    recurring_donation_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific recurring donation.
    """
    recurring_donation = recurring_donation_crud.get(db, id=recurring_donation_id)
    if not recurring_donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring donation not found"
        )

    if recurring_donation.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return recurring_donation

@router.put("/recurring/{recurring_donation_id}", response_model=RecurringDonationResponse)
def update_recurring_donation(
    recurring_donation_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    recurring_donation_in: RecurringDonationUpdate
):
    """
    Update a recurring donation.
    """
    recurring_donation = recurring_donation_crud.get(db, id=recurring_donation_id)
    if not recurring_donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recurring donation not found"
        )

    if recurring_donation.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    recurring_donation = recurring_donation_crud.update(
        db, db_obj=recurring_donation, obj_in=recurring_donation_in
    )

    return recurring_donation

@router.get("/recurring", response_model=List[RecurringDonationResponse])
def list_recurring_donations(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    donor_id: Optional[int] = Query(None, description="Filter by donor"),
    active_only: bool = Query(True, description="Show only active recurring donations")
):
    """
    List recurring donations.
    """
    if donor_id:
        recurring_donations = recurring_donation_crud.get_by_donor(
            db, donor_id=donor_id, active_only=active_only
        )
    else:
        if active_only:
            recurring_donations = recurring_donation_crud.get_active_by_tenant(db, tenant_id=tenant_id)
        else:
            recurring_donations = (
                db.query(RecurringDonation)
                .filter(RecurringDonation.tenant_id == tenant_id)
                .all()
            )

    # Filter by tenant
    recurring_donations = [rd for rd in recurring_donations if rd.tenant_id == tenant_id]

    return recurring_donations

# Category Endpoints
@router.post("/categories", response_model=DonationCategoryResponse, status_code=status.HTTP_201_CREATED)
def create_donation_category(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    category_data: dict
):
    """
    Create a new donation category.
    """
    category_data["tenant_id"] = tenant_id
    category = donation_category_crud.create(db, obj_in=category_data)
    return category

@router.get("/categories", response_model=List[DonationCategoryResponse])
def list_donation_categories(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    active_only: bool = Query(True, description="Show only active categories")
):
    """
    List donation categories.
    """
    if active_only:
        categories = donation_category_crud.get_active(db, tenant_id=tenant_id)
    else:
        categories = (
            db.query(DonationCategory)
            .filter(DonationCategory.tenant_id == tenant_id)
            .order_by(DonationCategory.sort_order)
            .all()
        )

    return categories

# Campaign Endpoints
@router.post("/campaigns", response_model=DonationCampaignResponse, status_code=status.HTTP_201_CREATED)
def create_donation_campaign(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    campaign_data: dict
):
    """
    Create a new donation campaign.
    """
    campaign_data["tenant_id"] = tenant_id
    campaign = donation_campaign_crud.create(db, obj_in=campaign_data)
    return campaign

@router.get("/campaigns", response_model=List[DonationCampaignResponse])
def list_donation_campaigns(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    active_only: bool = Query(True, description="Show only active campaigns"),
    featured_only: bool = Query(False, description="Show only featured campaigns")
):
    """
    List donation campaigns.
    """
    if featured_only:
        campaigns = donation_campaign_crud.get_featured(db, tenant_id=tenant_id)
    elif active_only:
        campaigns = donation_campaign_crud.get_active(db, tenant_id=tenant_id)
    else:
        campaigns = (
            db.query(DonationCampaign)
            .filter(DonationCampaign.tenant_id == tenant_id)
            .all()
        )

    return campaigns

@router.get("/campaigns/{campaign_id}", response_model=DonationCampaignResponse)
def get_donation_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific donation campaign.
    """
    campaign = donation_campaign_crud.get(db, id=campaign_id)
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )

    if campaign.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return campaign

# Analytics Endpoints
@router.get("/analytics/summary", response_model=DonationAnalytics)
def get_donation_analytics(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    date_from: Optional[date] = Query(None, description="Start date for analytics"),
    date_to: Optional[date] = Query(None, description="End date for analytics")
):
    """
    Get donation analytics summary.
    """
    donations, total_count = donation_crud.get_with_filters(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to, limit=10000
    )

    completed_donations = [d for d in donations if d.status == DonationStatus.COMPLETED]

    if completed_donations:
        total_amount = sum(d.amount for d in completed_donations)
        total_donations = len(completed_donations)
        avg_donation = total_amount / total_donations
        largest_donation = max(d.amount for d in completed_donations)
        smallest_donation = min(d.amount for d in completed_donations)
        unique_donors = len(set(d.donor_id for d in completed_donations))

        # Calculate new vs returning donors
        all_donors = set(d.donor_id for d in completed_donations)
        if date_from:
            prior_donations, _ = donation_crud.get_with_filters(
                db, tenant_id=tenant_id, date_to=date_from - timedelta(days=1), limit=10000
            )
            prior_donors = set(d.donor_id for d in prior_donations if d.status == DonationStatus.COMPLETED)
            new_donors = len(all_donors - prior_donors)
            returning_donors = len(all_donors & prior_donors)
        else:
            new_donors = len(all_donors)
            returning_donors = 0

        # Get recurring donors
        recurring_donors = set()
        for d in completed_donations:
            if d.recurring_donation_id:
                recurring_donors.add(d.donor_id)

        return DonationAnalytics(
            total_donations=total_donations,
            total_amount=total_amount,
            tax_deductible_amount=sum(d.amount for d in completed_donations if d.is_tax_deductible),
            average_donation=avg_donation,
            largest_donation=largest_donation,
            smallest_donation=smallest_donation,
            unique_donors=unique_donors,
            new_donors=new_donors,
            returning_donors=returning_donors,
            recurring_donors=len(recurring_donors),
            currency=completed_donations[0].currency if completed_donations else "USD",
            growth_rate=0.0,  # TODO: Calculate from previous period
            retention_rate=(returning_donors / len(all_donors) * 100) if all_donors else 0
        )
    else:
        return DonationAnalytics()

@router.get("/analytics/categories", response_model=List[CategoryAnalytics])
def get_category_analytics(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    date_from: Optional[date] = Query(None, description="Start date for analytics"),
    date_to: Optional[date] = Query(None, description="End date for analytics")
):
    """
    Get category-based analytics.
    """
    donations, _ = donation_crud.get_with_filters(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to, limit=10000
    )

    completed_donations = [d for d in donations if d.status == DonationStatus.COMPLETED]

    if not completed_donations:
        return []

    total_amount = sum(d.amount for d in completed_donations)

    # Group by category
    category_stats = {}
    for donation in completed_donations:
        if donation.category_id:
            category_id = donation.category_id
            category_name = donation.category.name if donation.category else "Unknown"

            if category_id not in category_stats:
                category_stats[category_id] = {
                    "category_name": category_name,
                    "count": 0,
                    "amount": 0,
                    "tax_deductible": 0
                }

            category_stats[category_id]["count"] += 1
            category_stats[category_id]["amount"] += donation.amount
            if donation.is_tax_deductible:
                category_stats[category_id]["tax_deductible"] += donation.amount

    analytics = []
    for category_id, stats in category_stats.items():
        analytics.append(CategoryAnalytics(
            category_id=category_id,
            category_name=stats["category_name"],
            donation_count=stats["count"],
            total_amount=stats["amount"],
            tax_deductible_amount=stats["tax_deductible"],
            average_donation=stats["amount"] / stats["count"],
            percentage=float(stats["amount"] / total_amount * 100)
        ))

    return sorted(analytics, key=lambda x: x.total_amount, reverse=True)

@router.get("/analytics/campaigns", response_model=List[CampaignAnalytics])
def get_campaign_analytics(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    date_from: Optional[date] = Query(None, description="Start date for analytics"),
    date_to: Optional[date] = Query(None, description="End date for analytics")
):
    """
    Get campaign-based analytics.
    """
    donations, _ = donation_crud.get_with_filters(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to, limit=10000
    )

    completed_donations = [d for d in donations if d.status == DonationStatus.COMPLETED]

    if not completed_donations:
        return []

    # Group by campaign
    campaign_stats = {}
    for donation in completed_donations:
        if donation.campaign_id:
            campaign_id = donation.campaign_id
            campaign_name = donation.campaign.name if donation.campaign else "Unknown"

            if campaign_id not in campaign_stats:
                campaign_stats[campaign_id] = {
                    "campaign_name": campaign_name,
                    "goal_amount": donation.campaign.goal_amount if donation.campaign else None,
                    "count": 0,
                    "amount": 0
                }

            campaign_stats[campaign_id]["count"] += 1
            campaign_stats[campaign_id]["amount"] += donation.amount

    analytics = []
    for campaign_id, stats in campaign_stats.items():
        progress = 0
        if stats["goal_amount"]:
            progress = float(stats["amount"] / stats["goal_amount"] * 100)

        analytics.append(CampaignAnalytics(
            campaign_id=campaign_id,
            campaign_name=stats["campaign_name"],
            donation_count=stats["count"],
            total_amount=stats["amount"],
            goal_amount=stats["goal_amount"],
            progress_percentage=progress
        ))

    return sorted(analytics, key=lambda x: x.total_amount, reverse=True)