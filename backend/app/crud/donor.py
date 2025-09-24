from typing import List, Optional, Dict, Any
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.crud.base import CRUDBase
from app.models.donor import DonorPreferences, DonorTaxInformation, DonorProfile
from app.models.user import User
from app.models.donation import Donation, DonationStatus
from app.schemas.donor import (
    DonorPreferencesCreate, DonorPreferencesUpdate,
    DonorTaxInformationCreate, DonorTaxInformationUpdate,
    DonorProfileCreate, DonorProfileUpdate
)

class DonorPreferencesCRUD(CRUDBase[DonorPreferences, DonorPreferencesCreate, DonorPreferencesUpdate]):
    def get_by_user(self, db: Session, *, user_id: int) -> Optional[DonorPreferences]:
        return db.query(self.model).filter(DonorPreferences.user_id == user_id).first()

    def create_or_update(self, db: Session, *, user_id: int, obj_in: DonorPreferencesCreate) -> DonorPreferences:
        existing = self.get_by_user(db, user_id=user_id)
        if existing:
            return self.update(db, db_obj=existing, obj_in=obj_in)
        else:
            obj_data = obj_in.dict()
            obj_data["user_id"] = user_id
            return self.create(db, obj_in=obj_data)

class DonorTaxInformationCRUD(CRUDBase[DonorTaxInformation, DonorTaxInformationCreate, DonorTaxInformationUpdate]):
    def get_by_user(self, db: Session, *, user_id: int) -> Optional[DonorTaxInformation]:
        return db.query(self.model).filter(DonorTaxInformation.user_id == user_id).first()

    def create_or_update(self, db: Session, *, user_id: int, obj_in: DonorTaxInformationCreate) -> DonorTaxInformation:
        existing = self.get_by_user(db, user_id=user_id)
        if existing:
            return self.update(db, db_obj=existing, obj_in=obj_in)
        else:
            obj_data = obj_in.dict()
            obj_data["user_id"] = user_id
            return self.create(db, obj_in=obj_data)

    def get_tax_info_summary(self, db: Session, *, tenant_id: int, year: int = None) -> List[Dict[str, Any]]:
        """Get tax information summary for reporting"""
        query = (
            db.query(
                DonorTaxInformation.user_id,
                DonorTaxInformation.donor_name,
                DonorTaxInformation.is_business,
                DonorTaxInformation.business_name,
                func.sum(Donation.amount).label("total_donations"),
                func.sum(Donation.amount).label("tax_deductible_amount")
            )
            .join(Donation, Donation.donor_id == DonorTaxInformation.user_id)
            .filter(
                and_(
                    DonorTaxInformation.tenant_id == tenant_id,
                    Donation.status == DonationStatus.COMPLETED,
                    Donation.is_tax_deductible == True
                )
            )
            .group_by(DonorTaxInformation.user_id, DonorTaxInformation.donor_name,
                     DonorTaxInformation.is_business, DonorTaxInformation.business_name)
        )

        if year:
            query = query.filter(func.extract('year', Donation.created_at) == year)

        results = query.all()
        return [
            {
                "user_id": row.user_id,
                "donor_name": row.donor_name,
                "is_business": row.is_business,
                "business_name": row.business_name,
                "total_donations": row.total_donations or 0.0,
                "tax_deductible_amount": row.tax_deductible_amount or 0.0
            }
            for row in results
        ]

class DonorProfileCRUD(CRUDBase[DonorProfile, DonorProfileCreate, DonorProfileUpdate]):
    def get_by_user(self, db: Session, *, user_id: int) -> Optional[DonorProfile]:
        return db.query(self.model).filter(DonorProfile.user_id == user_id).first()

    def create_or_update(self, db: Session, *, user_id: int, obj_in: DonorProfileCreate) -> DonorProfile:
        existing = self.get_by_user(db, user_id=user_id)
        if existing:
            return self.update(db, db_obj=existing, obj_in=obj_in)
        else:
            obj_data = obj_in.dict()
            obj_data["user_id"] = user_id
            return self.create(db, obj_in=obj_data)

    def update_from_donations(self, db: Session, *, user_id: int) -> DonorProfile:
        """Update donor profile based on donation history"""
        from app.crud.donation import donation_crud

        # Get donor statistics
        stats = donation_crud.get_donor_statistics(db, donor_id=user_id)

        # Get recurring donations
        from app.models.donation import RecurringDonation
        recurring_donations = (
            db.query(RecurringDonation)
            .filter(
                and_(
                    RecurringDonation.donor_id == user_id,
                    RecurringDonation.is_active == True
                )
            )
            .all()
        )

        # Calculate engagement score (0-100)
        engagement_score = self._calculate_engagement_score(stats, recurring_donations)

        # Determine donor tier
        donor_tier = self._calculate_donor_tier(stats["total_amount"], engagement_score)

        # Get or create profile
        profile = self.get_by_user(db, user_id=user_id)
        if not profile:
            profile = DonorProfile(
                user_id=user_id,
                total_donations=stats["total_donations"],
                tax_deductible_amount=stats["tax_deductible_amount"],
                donation_count=stats["total_donations"],
                first_donation_date=stats["first_donation_date"],
                last_donation_date=stats["last_donation_date"],
                average_donation=stats["average_donation"],
                largest_donation=stats["largest_donation"],
                has_recurring_donations=len(recurring_donations) > 0,
                active_recurring_count=len(recurring_donations),
                total_recurring_amount=sum(rd.amount for rd in recurring_donations),
                engagement_score=engagement_score,
                donor_tier=donor_tier,
                lifetime_value=self._calculate_lifetime_value(stats, recurring_donations)
            )
            db.add(profile)
        else:
            profile.total_donations = stats["total_donations"]
            profile.tax_deductible_amount = stats["tax_deductible_amount"]
            profile.donation_count = stats["total_donations"]
            profile.first_donation_date = stats["first_donation_date"]
            profile.last_donation_date = stats["last_donation_date"]
            profile.average_donation = stats["average_donation"]
            profile.largest_donation = stats["largest_donation"]
            profile.has_recurring_donations = len(recurring_donations) > 0
            profile.active_recurring_count = len(recurring_donations)
            profile.total_recurring_amount = sum(rd.amount for rd in recurring_donations)
            profile.engagement_score = engagement_score
            profile.donor_tier = donor_tier
            profile.lifetime_value = self._calculate_lifetime_value(stats, recurring_donations)
            profile.last_calculated = datetime.utcnow()

        db.commit()
        db.refresh(profile)
        return profile

    def _calculate_engagement_score(self, stats: Dict[str, Any], recurring_donations: List) -> int:
        """Calculate engagement score based on donation patterns"""
        score = 0

        # Base score from donation frequency
        if stats["total_donations"] >= 12:
            score += 30
        elif stats["total_donations"] >= 6:
            score += 20
        elif stats["total_donations"] >= 3:
            score += 10

        # Recurring donation bonus
        if recurring_donations:
            score += 20
            if len(recurring_donations) >= 2:
                score += 10

        # Amount consistency bonus
        if stats["total_donations"] > 0 and stats["average_donation"] > 0:
            consistency = stats["total_amount"] / (stats["average_donation"] * stats["total_donations"])
            if consistency >= 0.8:  # Within 80% consistency
                score += 20

        # Recency bonus
        if stats["last_donation_date"]:
            days_since_last = (datetime.utcnow() - stats["last_donation_date"]).days
            if days_since_last <= 30:
                score += 20
            elif days_since_last <= 90:
                score += 10

        return min(score, 100)  # Cap at 100

    def _calculate_donor_tier(self, total_amount: float, engagement_score: int) -> str:
        """Calculate donor tier based on giving and engagement"""
        if total_amount >= 10000 and engagement_score >= 80:
            return "platinum"
        elif total_amount >= 5000 and engagement_score >= 60:
            return "gold"
        elif total_amount >= 1000 and engagement_score >= 40:
            return "silver"
        else:
            return "bronze"

    def _calculate_lifetime_value(self, stats: Dict[str, Any], recurring_donations: List) -> float:
        """Calculate projected lifetime value"""
        ltv = stats["total_amount"]

        # Add projected recurring donations (next 12 months)
        for rd in recurring_donations:
            if rd.frequency == "monthly":
                ltv += rd.amount * 12
            elif rd.frequency == "weekly":
                ltv += rd.amount * 52
            elif rd.frequency == "bi-weekly":
                ltv += rd.amount * 26
            elif rd.frequency == "yearly":
                ltv += rd.amount

        return ltv

    def get_top_donors(self, db: Session, *, tenant_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get top donors by total amount"""
        from app.crud.donation import donation_crud

        # Get all donations for tenant
        donations, _ = donation_crud.get_with_filters(db, tenant_id=tenant_id, limit=10000)

        # Aggregate by donor
        donor_stats = {}
        for donation in donations:
            if donation.status == DonationStatus.COMPLETED:
                if donation.donor_id not in donor_stats:
                    donor_stats[donation.donor_id] = {
                        "total_amount": 0,
                        "donation_count": 0,
                        "donor_name": donation.donor_name or f"Donor {donation.donor_id}"
                    }

                donor_stats[donation.donor_id]["total_amount"] += donation.amount
                donor_stats[donation.donor_id]["donation_count"] += 1

        # Sort by total amount and return top N
        sorted_donors = sorted(
            donor_stats.items(),
            key=lambda x: x[1]["total_amount"],
            reverse=True
        )[:limit]

        return [
            {
                "user_id": user_id,
                "donor_name": stats["donor_name"],
                "total_amount": stats["total_amount"],
                "donation_count": stats["donation_count"],
                "average_donation": stats["total_amount"] / stats["donation_count"] if stats["donation_count"] > 0 else 0
            }
            for user_id, stats in sorted_donors
        ]

    def get_donor_analytics(self, db: Session, *, tenant_id: int, date_from: date = None, date_to: date = None) -> Dict[str, Any]:
        """Get comprehensive donor analytics"""
        from app.crud.donation import donation_crud
        from app.models.donation import DonationType

        # Get donations with filters
        donations, total_count = donation_crud.get_with_filters(
            db, tenant_id=tenant_id, date_from=date_from, date_to=date_to, limit=10000
        )

        completed_donations = [d for d in donations if d.status == DonationStatus.COMPLETED]

        # Basic statistics
        total_amount = sum(d.amount for d in completed_donations)
        unique_donors = len(set(d.donor_id for d in completed_donations))

        # New vs returning donors
        all_donors = set(d.donor_id for d in completed_donations)
        returning_donors = set()
        new_donors = set()

        if date_from:
            # Get donors who donated before the date range
            prior_donations, _ = donation_crud.get_with_filters(
                db, tenant_id=tenant_id, date_to=date_from - timedelta(days=1), limit=10000
            )
            prior_donors = set(d.donor_id for d in prior_donations if d.status == DonationStatus.COMPLETED)

            returning_donors = all_donors & prior_donors
            new_donors = all_donors - prior_donors
        else:
            # If no date range, assume all are new donors for first-time analysis
            new_donors = all_donors

        # Donation type breakdown
        type_breakdown = {}
        for donation in completed_donations:
            donation_type = donation.donation_type.value
            if donation_type not in type_breakdown:
                type_breakdown[donation_type] = {"count": 0, "amount": 0}
            type_breakdown[donation_type]["count"] += 1
            type_breakdown[donation_type]["amount"] += donation.amount

        # Recurring donor analysis
        recurring_donors = set()
        for donation in completed_donations:
            if donation.recurring_donation_id:
                recurring_donors.add(donation.donor_id)

        return {
            "total_donors": unique_donors,
            "new_donors": len(new_donors),
            "returning_donors": len(returning_donors),
            "recurring_donors": len(recurring_donors),
            "retention_rate": (len(returning_donors) / len(all_donors) * 100) if all_donors else 0,
            "average_donation": total_amount / len(completed_donations) if completed_donations else 0,
            "total_amount": total_amount,
            "donation_type_breakdown": type_breakdown,
            "recurring_rate": (len(recurring_donors) / unique_donors * 100) if unique_donors else 0
        }

donor_preferences_crud = DonorPreferencesCRUD(DonorPreferences)
donor_tax_info_crud = DonorTaxInformationCRUD(DonorTaxInformation)
donor_profile_crud = DonorProfileCRUD(DonorProfile)