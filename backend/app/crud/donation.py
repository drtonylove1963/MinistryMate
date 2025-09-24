from typing import List, Optional, Dict, Any
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.crud.base import CRUDBase
from app.models.donation import Donation, DonationCategory, DonationCampaign, RecurringDonation, DonationStatus, DonationType
from app.schemas.donation import DonationCreate, DonationUpdate, RecurringDonationCreate, RecurringDonationUpdate

class DonationCRUD(CRUDBase[Donation, DonationCreate, DonationUpdate]):
    def create_with_donor(self, db: Session, *, obj_in: DonationCreate, donor_id: int) -> Donation:
        obj_data = obj_in.dict()
        obj_data["donor_id"] = donor_id
        obj_data["status"] = DonationStatus.PENDING
        db_obj = Donation(**obj_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_by_donor(self, db: Session, *, donor_id: int, skip: int = 0, limit: int = 100) -> List[Donation]:
        return (
            db.query(self.model)
            .filter(Donation.donor_id == donor_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_campaign(self, db: Session, *, campaign_id: int, skip: int = 0, limit: int = 100) -> List[Donation]:
        return (
            db.query(self.model)
            .filter(Donation.campaign_id == campaign_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_category(self, db: Session, *, category_id: int, skip: int = 0, limit: int = 100) -> List[Donation]:
        return (
            db.query(self.model)
            .filter(Donation.category_id == category_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_status(self, db: Session, *, status: DonationStatus, skip: int = 0, limit: int = 100) -> List[Donation]:
        return (
            db.query(self.model)
            .filter(Donation.status == status)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_with_filters(
        self,
        db: Session,
        *,
        tenant_id: int,
        skip: int = 0,
        limit: int = 100,
        status: Optional[DonationStatus] = None,
        donation_type: Optional[DonationType] = None,
        category_id: Optional[int] = None,
        campaign_id: Optional[int] = None,
        donor_id: Optional[int] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        currency: Optional[str] = None,
        is_tax_deductible: Optional[bool] = None,
        is_anonymous: Optional[bool] = None
    ) -> tuple[List[Donation], int]:
        query = db.query(self.model).filter(Donation.tenant_id == tenant_id)

        if status:
            query = query.filter(Donation.status == status)
        if donation_type:
            query = query.filter(Donation.donation_type == donation_type)
        if category_id:
            query = query.filter(Donation.category_id == category_id)
        if campaign_id:
            query = query.filter(Donation.campaign_id == campaign_id)
        if donor_id:
            query = query.filter(Donation.donor_id == donor_id)
        if date_from:
            query = query.filter(Donation.created_at >= date_from)
        if date_to:
            query = query.filter(Donation.created_at <= date_to)
        if min_amount is not None:
            query = query.filter(Donation.amount >= min_amount)
        if max_amount is not None:
            query = query.filter(Donation.amount <= max_amount)
        if currency:
            query = query.filter(Donation.currency == currency)
        if is_tax_deductible is not None:
            query = query.filter(Donation.is_tax_deductible == is_tax_deductible)
        if is_anonymous is not None:
            query = query.filter(Donation.is_anonymous == is_anonymous)

        total = query.count()
        donations = query.order_by(Donation.created_at.desc()).offset(skip).limit(limit).all()
        return donations, total

    def get_total_amount_by_campaign(self, db: Session, *, campaign_id: int) -> float:
        result = (
            db.query(func.sum(Donation.amount))
            .filter(
                and_(
                    Donation.campaign_id == campaign_id,
                    Donation.status == DonationStatus.COMPLETED
                )
            )
            .scalar()
        )
        return result or 0.0

    def get_total_amount_by_category(self, db: Session, *, category_id: int) -> float:
        result = (
            db.query(func.sum(Donation.amount))
            .filter(
                and_(
                    Donation.category_id == category_id,
                    Donation.status == DonationStatus.COMPLETED
                )
            )
            .scalar()
        )
        return result or 0.0

    def get_donor_statistics(self, db: Session, *, donor_id: int) -> Dict[str, Any]:
        donations = db.query(self.model).filter(Donation.donor_id == donor_id).all()

        if not donations:
            return {
                "total_donations": 0,
                "total_amount": 0.0,
                "average_donation": 0.0,
                "largest_donation": 0.0,
                "smallest_donation": 0.0,
                "first_donation_date": None,
                "last_donation_date": None,
                "tax_deductible_amount": 0.0
            }

        amounts = [d.amount for d in donations]
        completed_donations = [d for d in donations if d.status == DonationStatus.COMPLETED]
        completed_amounts = [d.amount for d in completed_donations]

        return {
            "total_donations": len(donations),
            "total_amount": sum(amounts),
            "average_donation": sum(amounts) / len(amounts) if amounts else 0.0,
            "largest_donation": max(amounts) if amounts else 0.0,
            "smallest_donation": min(amounts) if amounts else 0.0,
            "first_donation_date": min(d.created_at for d in donations),
            "last_donation_date": max(d.created_at for d in donations),
            "tax_deductible_amount": sum(d.amount for d in completed_donations if d.is_tax_deductible)
        }

class RecurringDonationCRUD(CRUDBase[RecurringDonation, RecurringDonationCreate, RecurringDonationUpdate]):
    def create_with_donor(self, db: Session, *, obj_in: RecurringDonationCreate, donor_id: int) -> RecurringDonation:
        obj_data = obj_in.dict()
        obj_data["donor_id"] = donor_id
        obj_data["status"] = DonationStatus.PENDING
        db_obj = RecurringDonation(**obj_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_by_donor(self, db: Session, *, donor_id: int, active_only: bool = True) -> List[RecurringDonation]:
        query = db.query(self.model).filter(RecurringDonation.donor_id == donor_id)
        if active_only:
            query = query.filter(RecurringDonation.is_active == True)
        return query.all()

    def get_active_by_tenant(self, db: Session, *, tenant_id: int) -> List[RecurringDonation]:
        return (
            db.query(self.model)
            .filter(
                and_(
                    RecurringDonation.tenant_id == tenant_id,
                    RecurringDonation.is_active == True
                )
            )
            .all()
        )

    def get_due_for_processing(self, db: Session, *, tenant_id: int = None) -> List[RecurringDonation]:
        today = date.today()
        query = db.query(self.model).filter(
            and_(
                RecurringDonation.is_active == True,
                RecurringDonation.next_donation_date <= today,
                RecurringDonation.status.in_([DonationStatus.PENDING, DonationStatus.COMPLETED])
            )
        )

        if tenant_id:
            query = query.filter(RecurringDonation.tenant_id == tenant_id)

        return query.all()

    def update_next_donation_date(self, db: Session, *, recurring_donation: RecurringDonation) -> RecurringDonation:
        # Calculate next donation date based on frequency
        from datetime import timedelta
        import dateutil.relativedelta

        if not recurring_donation.next_donation_date:
            next_date = recurring_donation.start_date
        else:
            next_date = recurring_donation.next_donation_date

        if recurring_donation.frequency == "daily":
            next_date += timedelta(days=recurring_donation.interval_count)
        elif recurring_donation.frequency == "weekly":
            next_date += timedelta(weeks=recurring_donation.interval_count)
        elif recurring_donation.frequency == "bi-weekly":
            next_date += timedelta(weeks=2 * recurring_donation.interval_count)
        elif recurring_donation.frequency == "monthly":
            next_date += dateutil.relativedelta.relativedelta(months=recurring_donation.interval_count)
        elif recurring_donation.frequency == "quarterly":
            next_date += dateutil.relativedelta.relativedelta(months=3 * recurring_donation.interval_count)
        elif recurring_donation.frequency == "yearly":
            next_date += dateutil.relativedelta.relativedelta(years=recurring_donation.interval_count)

        recurring_donation.next_donation_date = next_date
        db.commit()
        db.refresh(recurring_donation)
        return recurring_donation

class DonationCategoryCRUD(CRUDBase[DonationCategory, dict, dict]):
    def get_active(self, db: Session, *, tenant_id: int) -> List[DonationCategory]:
        return (
            db.query(self.model)
            .filter(
                and_(
                    DonationCategory.tenant_id == tenant_id,
                    DonationCategory.is_active == True
                )
            )
            .order_by(DonationCategory.sort_order)
            .all()
        )

class DonationCampaignCRUD(CRUDBase[DonationCampaign, dict, dict]):
    def get_active(self, db: Session, *, tenant_id: int) -> List[DonationCampaign]:
        today = date.today()
        return (
            db.query(self.model)
            .filter(
                and_(
                    DonationCampaign.tenant_id == tenant_id,
                    DonationCampaign.is_active == True,
                    or_(
                        DonationCampaign.end_date.is_(None),
                        DonationCampaign.end_date >= today
                    )
                )
            )
            .all()
        )

    def get_featured(self, db: Session, *, tenant_id: int) -> List[DonationCampaign]:
        today = date.today()
        return (
            db.query(self.model)
            .filter(
                and_(
                    DonationCampaign.tenant_id == tenant_id,
                    DonationCampaign.featured == True,
                    DonationCampaign.is_active == True,
                    or_(
                        DonationCampaign.end_date.is_(None),
                        DonationCampaign.end_date >= today
                    )
                )
            )
            .all()
        )

donation_crud = DonationCRUD(Donation)
recurring_donation_crud = RecurringDonationCRUD(RecurringDonation)
donation_category_crud = DonationCategoryCRUD(DonationCategory)
donation_campaign_crud = DonationCampaignCRUD(DonationCampaign)