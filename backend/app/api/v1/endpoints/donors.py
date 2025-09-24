from typing import List, Optional, Dict, Any
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.database import get_db, get_current_tenant_id
from app.core.security import get_current_user
from app.models.user import User
from app.models.donor import DonorPreferences, DonorTaxInformation, DonorProfile
from app.schemas.donor import (
    DonorPreferencesCreate, DonorPreferencesUpdate, DonorPreferencesResponse,
    DonorTaxInformationCreate, DonorTaxInformationUpdate, DonorTaxInformationResponse,
    DonorProfileCreate, DonorProfileUpdate, DonorProfileResponse,
    DonorSummary, DonorProfileComplete, DonorListFilter, DonorListResponse,
    DonorAnalyticsResponse, DonorEngagementMetrics
)
from app.crud.donor import (
    donor_preferences_crud, donor_tax_info_crud, donor_profile_crud
)

router = APIRouter()

# Donor Preferences Endpoints
@router.post("/preferences", response_model=DonorPreferencesResponse, status_code=status.HTTP_201_CREATED)
def create_donor_preferences(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    preferences_in: DonorPreferencesCreate
):
    """
    Create donor preferences.
    """
    # Validate user belongs to tenant
    if preferences_in.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only create preferences for yourself"
        )

    preferences = donor_preferences_crud.create(db, obj_in=preferences_in)
    return preferences

@router.get("/preferences/{user_id}", response_model=DonorPreferencesResponse)
def get_donor_preferences(
    user_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get donor preferences for a user.
    """
    # Users can only access their own preferences or admins can access any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    preferences = donor_preferences_crud.get_by_user(db, user_id=user_id)
    if not preferences:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donor preferences not found"
        )

    return preferences

@router.put("/preferences/{user_id}", response_model=DonorPreferencesResponse)
def update_donor_preferences(
    user_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    preferences_in: DonorPreferencesUpdate
):
    """
    Update donor preferences.
    """
    # Users can only update their own preferences or admins can update any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    preferences = donor_preferences_crud.get_by_user(db, user_id=user_id)
    if not preferences:
        # Create if doesn't exist
        create_data = DonorPreferencesCreate(
            user_id=user_id,
            **preferences_in.dict(exclude_unset=True)
        )
        preferences = donor_preferences_crud.create(db, obj_in=create_data)
    else:
        preferences = donor_preferences_crud.update(
            db, db_obj=preferences, obj_in=preferences_in
        )

    return preferences

# Tax Information Endpoints
@router.post("/tax-info", response_model=DonorTaxInformationResponse, status_code=status.HTTP_201_CREATED)
def create_donor_tax_info(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    tax_info_in: DonorTaxInformationCreate
):
    """
    Create donor tax information.
    """
    # Users can only create tax info for themselves
    if tax_info_in.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only create tax information for yourself"
        )

    tax_info = donor_tax_info_crud.create(db, obj_in=tax_info_in)
    return tax_info

@router.get("/tax-info/{user_id}", response_model=DonorTaxInformationResponse)
def get_donor_tax_info(
    user_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get donor tax information for a user.
    """
    # Users can only access their own tax info or admins can access any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    tax_info = donor_tax_info_crud.get_by_user(db, user_id=user_id)
    if not tax_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donor tax information not found"
        )

    return tax_info

@router.put("/tax-info/{user_id}", response_model=DonorTaxInformationResponse)
def update_donor_tax_info(
    user_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    tax_info_in: DonorTaxInformationUpdate
):
    """
    Update donor tax information.
    """
    # Users can only update their own tax info or admins can update any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    tax_info = donor_tax_info_crud.get_by_user(db, user_id=user_id)
    if not tax_info:
        # Create if doesn't exist
        create_data = DonorTaxInformationCreate(
            user_id=user_id,
            **tax_info_in.dict(exclude_unset=True)
        )
        tax_info = donor_tax_info_crud.create(db, obj_in=create_data)
    else:
        tax_info = donor_tax_info_crud.update(
            db, db_obj=tax_info, obj_in=tax_info_in
        )

    return tax_info

# Donor Profile Endpoints
@router.post("/profiles", response_model=DonorProfileResponse, status_code=status.HTTP_201_CREATED)
def create_donor_profile(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    profile_in: DonorProfileCreate
):
    """
    Create donor profile.
    """
    # Validate user belongs to tenant
    if profile_in.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only create profile for yourself"
        )

    profile = donor_profile_crud.create(db, obj_in=profile_in)
    return profile

@router.get("/profiles/{user_id}", response_model=DonorProfileResponse)
def get_donor_profile(
    user_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get donor profile for a user.
    """
    # Users can only access their own profile or admins can access any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    profile = donor_profile_crud.get_by_user(db, user_id=user_id)
    if not profile:
        # Auto-create profile from donation history
        profile = donor_profile_crud.update_from_donations(db, user_id=user_id)

    return profile

@router.put("/profiles/{user_id}", response_model=DonorProfileResponse)
def update_donor_profile(
    user_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    profile_in: DonorProfileUpdate
):
    """
    Update donor profile.
    """
    # Users can only update their own profile or admins can update any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    profile = donor_profile_crud.get_by_user(db, user_id=user_id)
    if not profile:
        # Create if doesn't exist
        create_data = DonorProfileCreate(
            user_id=user_id,
            **profile_in.dict(exclude_unset=True)
        )
        profile = donor_profile_crud.create(db, obj_in=create_data)
    else:
        profile = donor_profile_crud.update(
            db, db_obj=profile, obj_in=profile_in
        )

    return profile

@router.post("/profiles/{user_id}/refresh", response_model=DonorProfileResponse)
def refresh_donor_profile(
    user_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Refresh donor profile from donation history.
    """
    # Users can only refresh their own profile or admins can refresh any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    profile = donor_profile_crud.update_from_donations(db, user_id=user_id)
    return profile

# Complete Donor Profile
@router.get("/me/profile", response_model=DonorProfileComplete)
def get_my_complete_profile(
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get complete donor profile for current user.
    """
    # Get all profile components
    profile = donor_profile_crud.get_by_user(db, user_id=current_user.id)
    preferences = donor_preferences_crud.get_by_user(db, user_id=current_user.id)
    tax_info = donor_tax_info_crud.get_by_user(db, user_id=current_user.id)

    # Auto-create profile if it doesn't exist
    if not profile:
        profile = donor_profile_crud.update_from_donations(db, user_id=current_user.id)

    return DonorProfileComplete(
        user_id=current_user.id,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        email=current_user.email,
        phone=current_user.phone,
        is_active=current_user.is_active,
        profile=profile,
        preferences=preferences,
        tax_info=tax_info
    )

# Donor List and Analytics
@router.get("/", response_model=DonorListResponse)
def list_donors(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    donor_tier: Optional[str] = Query(None, description="Filter by donor tier"),
    has_recurring: Optional[bool] = Query(None, description="Filter by recurring donations"),
    min_donations: Optional[int] = Query(None, ge=0, description="Minimum number of donations"),
    max_donations: Optional[int] = Query(None, ge=0, description="Maximum number of donations"),
    min_amount: Optional[float] = Query(None, ge=0, description="Minimum total amount"),
    max_amount: Optional[float] = Query(None, ge=0, description="Maximum total amount"),
    date_from: Optional[date] = Query(None, description="Filter from date"),
    date_to: Optional[date] = Query(None, description="Filter to date"),
    engagement_score_min: Optional[int] = Query(None, ge=0, le=100, description="Minimum engagement score"),
    engagement_score_max: Optional[int] = Query(None, ge=0, le=100, description="Maximum engagement score"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    search: Optional[str] = Query(None, description="Search by name or email")
):
    """
    List donors with filtering and search.
    """
    from app.crud.donation import donation_crud
    from app.models.donation import DonationStatus

    # Get all users who have donated in this tenant
    donations, _ = donation_crud.get_with_filters(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to, limit=100000
    )

    # Get unique donor IDs
    donor_ids = set()
    for donation in donations:
        if donation.status == DonationStatus.COMPLETED:
            donor_ids.add(donation.donor_id)

    # Get user profiles for these donors
    donor_summaries = []
    for donor_id in donor_ids:
        # Get user info
        user = db.query(User).filter(User.id == donor_id).first()
        if not user or user.tenant_id != tenant_id:
            continue

        # Get donor profile
        profile = donor_profile_crud.get_by_user(db, user_id=donor_id)

        # Apply filters
        if donor_tier and profile and profile.donor_tier != donor_tier:
            continue
        if has_recurring is not None and profile and profile.has_recurring_donations != has_recurring:
            continue
        if min_donations and profile and profile.donation_count < min_donations:
            continue
        if max_donations and profile and profile.donation_count > max_donations:
            continue
        if min_amount and profile and profile.total_donations < min_amount:
            continue
        if max_amount and profile and profile.total_donations > max_amount:
            continue
        if engagement_score_min and profile and profile.engagement_score < engagement_score_min:
            continue
        if engagement_score_max and profile and profile.engagement_score > engagement_score_max:
            continue
        if is_active is not None and user.is_active != is_active:
            continue
        if search:
            search_term = search.lower()
            if (search_term not in user.first_name.lower() and
                search_term not in user.last_name.lower() and
                search_term not in user.email.lower()):
                continue

        donor_summaries.append(DonorSummary(
            user_id=user.id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            total_donations=profile.total_donations if profile else 0,
            donation_count=profile.donation_count if profile else 0,
            average_donation=profile.average_donation if profile else 0,
            first_donation_date=profile.first_donation_date if profile else None,
            last_donation_date=profile.last_donation_date if profile else None,
            donor_tier=profile.donor_tier if profile else "bronze",
            has_recurring_donations=profile.has_recurring_donations if profile else False,
            is_active=user.is_active
        ))

    # Sort and paginate
    donor_summaries.sort(key=lambda x: x.total_donations, reverse=True)

    total = len(donor_summaries)
    paginated_donors = donor_summaries[skip:skip + limit]

    total_amount = sum(d.total_donations for d in paginated_donors)
    average_donation = total_amount / len(paginated_donors) if paginated_donors else 0

    return DonorListResponse(
        donors=paginated_donors,
        total=total,
        page=skip // limit + 1,
        size=limit,
        total_amount=total_amount,
        average_donation=average_donation
    )

@router.get("/analytics", response_model=DonorAnalyticsResponse)
def get_donor_analytics(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    date_from: Optional[date] = Query(None, description="Start date for analytics"),
    date_to: Optional[date] = Query(None, description="End date for analytics")
):
    """
    Get comprehensive donor analytics.
    """
    from app.crud.donation import donation_crud
    from app.models.donation import DonationStatus, DonationType

    # Get basic donor analytics
    analytics = donor_profile_crud.get_donor_analytics(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to
    )

    # Get top donors
    top_donors = donor_profile_crud.get_top_donors(db, tenant_id=tenant_id, limit=10)

    # Get donor tier breakdown
    all_profiles = db.query(DonorProfile).filter(DonorProfile.tenant_id == tenant_id).all()
    tier_breakdown = {"bronze": 0, "silver": 0, "gold": 0, "platinum": 0}
    for profile in all_profiles:
        tier_breakdown[profile.donor_tier] += 1

    # Get giving frequency breakdown
    donations, _ = donation_crud.get_with_filters(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to, limit=100000
    )
    completed_donations = [d for d in donations if d.status == DonationStatus.COMPLETED]

    frequency_breakdown = {"one_time": 0, "recurring": 0, "pledge": 0}
    for donation in completed_donations:
        freq = donation.donation_type.value
        if freq in frequency_breakdown:
            frequency_breakdown[freq] += 1

    # Get monthly trends
    monthly_trends = {}
    for donation in completed_donations:
        month_key = donation.created_at.strftime("%Y-%m")
        if month_key not in monthly_trends:
            monthly_trends[month_key] = 0
        monthly_trends[month_key] += donation.amount

    return DonorAnalyticsResponse(
        total_donors=analytics["total_donors"],
        active_donors=len([p for p in all_profiles if p.user.is_active]),
        new_donors_this_month=analytics["new_donors"],
        returning_donors_this_month=analytics["returning_donors"],
        donor_retention_rate=analytics["retention_rate"],
        average_lifetime_value=analytics["total_amount"] / analytics["total_donors"] if analytics["total_donors"] > 0 else 0,
        donor_tier_breakdown=tier_breakdown,
        giving_frequency_breakdown=frequency_breakdown,
        top_donors=top_donors,
        monthly_trends=monthly_trends
    )

@router.get("/analytics/engagement", response_model=DonorEngagementMetrics)
def get_donor_engagement_metrics(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get donor engagement metrics.
    """
    all_profiles = db.query(DonorProfile).filter(DonorProfile.tenant_id == tenant_id).all()

    # Engagement score distribution
    engagement_distribution = {"0-20": 0, "21-40": 0, "41-60": 0, "61-80": 0, "81-100": 0}
    for profile in all_profiles:
        score = profile.engagement_score
        if score <= 20:
            engagement_distribution["0-20"] += 1
        elif score <= 40:
            engagement_distribution["21-40"] += 1
        elif score <= 60:
            engagement_distribution["41-60"] += 1
        elif score <= 80:
            engagement_distribution["61-80"] += 1
        else:
            engagement_distribution["81-100"] += 1

    # Communication preferences
    preferences = db.query(DonorPreferences).filter(DonorPreferences.tenant_id == tenant_id).all()
    comm_preferences = {"email": 0, "sms": 0, "both": 0}
    for pref in preferences:
        comm_preferences[pref.preferred_communication] += 1

    # Geographic distribution (simplified - would need proper address data)
    geographic_distribution = {"US": len(all_profiles), "Other": 0}

    # Donation patterns
    donation_patterns = {
        "average_engagement_score": sum(p.engagement_score for p in all_profiles) / len(all_profiles) if all_profiles else 0,
        "total_recurring_donors": len([p for p in all_profiles if p.has_recurring_donations]),
        "average_lifetime_value": sum(p.lifetime_value for p in all_profiles) / len(all_profiles) if all_profiles else 0
    }

    return DonorEngagementMetrics(
        engagement_score_distribution=engagement_distribution,
        communication_preferences=comm_preferences,
        geographic_distribution=geographic_distribution,
        donation_patterns=donation_patterns
    )