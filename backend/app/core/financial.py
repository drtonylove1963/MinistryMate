from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, date, timedelta
from decimal import Decimal
from collections import defaultdict
import calendar

from sqlalchemy import func, and_, or_, extract
from sqlalchemy.orm import Session

from app.models.donation import Donation, DonationStatus, DonationType
from app.models.donor import Donor
from app.models.campaign import DonationCampaign
from app.models.category import DonationCategory
from app.models.payment import PaymentTransaction, PaymentStatus
from app.core.config import settings


class FinancialAggregator:
    """Aggregate financial data for reports and analytics"""

    def __init__(self):
        self.base_currency = settings.BASE_CURRENCY

    def get_donation_summary(
        self,
        db: Session,
        tenant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        currency: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get donation summary statistics"""
        query = db.query(Donation).filter(Donation.tenant_id == tenant_id)

        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        if end_date:
            query = query.filter(Donation.created_at <= end_date)
        if currency:
            query = query.filter(Donation.currency == currency)

        donations = query.all()

        summary = {
            "total_donations": len(donations),
            "completed_donations": len([d for d in donations if d.status == DonationStatus.COMPLETED]),
            "pending_donations": len([d for d in donations if d.status == DonationStatus.PENDING]),
            "failed_donations": len([d for d in donations if d.status == DonationStatus.FAILED]),
            "total_amount": sum(d.amount for d in donations),
            "completed_amount": sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED),
            "average_donation": sum(d.amount for d in donations) / len(donations) if donations else Decimal('0'),
            "currency": currency or self.base_currency
        }

        return summary

    def get_monthly_donations(
        self,
        db: Session,
        tenant_id: int,
        year: int,
        currency: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get monthly donation breakdown for a year"""
        query = db.query(Donation).filter(
            Donation.tenant_id == tenant_id,
            extract('year', Donation.created_at) == year
        )

        if currency:
            query = query.filter(Donation.currency == currency)

        donations = query.all()

        monthly_data = defaultdict(lambda: {"count": 0, "amount": Decimal('0')})

        for donation in donations:
            month = donation.created_at.strftime("%Y-%m")
            monthly_data[month]["count"] += 1
            monthly_data[month]["amount"] += donation.amount

        # Fill in missing months
        all_months = [f"{year}-{month:02d}" for month in range(1, 13)]
        result = {}
        for month in all_months:
            result[month] = {
                "count": monthly_data[month]["count"],
                "amount": float(monthly_data[month]["amount"]),
                "currency": currency or self.base_currency
            }

        return result

    def get_donation_type_breakdown(
        self,
        db: Session,
        tenant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Get donation breakdown by type"""
        query = db.query(Donation).filter(Donation.tenant_id == tenant_id)

        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        if end_date:
            query = query.filter(Donation.created_at <= end_date)

        donations = query.all()

        type_breakdown = defaultdict(lambda: {"count": 0, "amount": Decimal('0')})

        for donation in donations:
            type_breakdown[donation.donation_type.value]["count"] += 1
            type_breakdown[donation.donation_type.value]["amount"] += donation.amount

        return {k: {"count": v["count"], "amount": float(v["amount"])} for k, v in type_breakdown.items()}

    def get_category_analytics(
        self,
        db: Session,
        tenant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[Dict[str, Any]]:
        """Get category-wise analytics"""
        query = db.query(
            DonationCategory.name,
            func.count(Donation.id).label('donation_count'),
            func.sum(Donation.amount).label('total_amount')
        ).join(
            Donation,
            Donation.category_id == DonationCategory.id
        ).filter(
            Donation.tenant_id == tenant_id,
            DonationCategory.tenant_id == tenant_id
        )

        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        if end_date:
            query = query.filter(Donation.created_at <= end_date)

        results = query.group_by(DonationCategory.name).all()

        return [
            {
                "category": result.name,
                "donation_count": result.donation_count,
                "total_amount": float(result.total_amount or 0),
                "average_amount": float(result.total_amount / result.donation_count) if result.donation_count > 0 else 0
            }
            for result in results
        ]

    def get_campaign_analytics(
        self,
        db: Session,
        tenant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> List[Dict[str, Any]]:
        """Get campaign-wise analytics"""
        query = db.query(
            DonationCampaign.name,
            DonationCampaign.goal_amount,
            func.count(Donation.id).label('donation_count'),
            func.sum(Donation.amount).label('raised_amount')
        ).join(
            Donation,
            Donation.campaign_id == DonationCampaign.id
        ).filter(
            Donation.tenant_id == tenant_id,
            DonationCampaign.tenant_id == tenant_id
        )

        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        if end_date:
            query = query.filter(Donation.created_at <= end_date)

        results = query.group_by(DonationCampaign.id).all()

        return [
            {
                "campaign": result.name,
                "goal_amount": float(result.goal_amount or 0),
                "raised_amount": float(result.raised_amount or 0),
                "donation_count": result.donation_count,
                "progress_percentage": float((result.raised_amount or 0) / result.goal_amount * 100) if result.goal_amount else 0,
                "status": "completed" if result.raised_amount and result.goal_amount and result.raised_amount >= result.goal_amount else "active"
            }
            for result in results
        ]

    def get_donor_analytics(
        self,
        db: Session,
        tenant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Get donor analytics and insights"""
        query = db.query(Donation).filter(Donation.tenant_id == tenant_id)

        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        if end_date:
            query = query.filter(Donation.created_at <= end_date)

        donations = query.all()

        if not donations:
            return {
                "total_donors": 0,
                "new_donors": 0,
                "returning_donors": 0,
                "average_donations_per_donor": 0,
                "donor_retention_rate": 0,
                "top_donors": []
            }

        # Group donations by donor
        donor_donations = defaultdict(list)
        for donation in donations:
            donor_donations[donation.donor_id].append(donation)

        # Calculate metrics
        total_donors = len(donor_donations)
        new_donors = len([donor_id for donor_id, donations_list in donor_donations.items() if len(donations_list) == 1])
        returning_donors = total_donors - new_donors
        avg_donations_per_donor = sum(len(donations_list) for donations_list in donor_donations.values()) / total_donors

        # Calculate retention rate (simplified)
        retention_rate = (returning_donors / total_donors * 100) if total_donors > 0 else 0

        # Get top donors
        donor_totals = {
            donor_id: sum(d.amount for d in donations_list)
            for donor_id, donations_list in donor_donations.items()
        }

        top_donors = sorted(donor_totals.items(), key=lambda x: x[1], reverse=True)[:10]

        return {
            "total_donors": total_donors,
            "new_donors": new_donors,
            "returning_donors": returning_donors,
            "average_donations_per_donor": round(avg_donations_per_donor, 2),
            "donor_retention_rate": round(retention_rate, 2),
            "top_donors": [{"donor_id": donor_id, "total_amount": float(amount)} for donor_id, amount in top_donors]
        }

    def get_payment_analytics(
        self,
        db: Session,
        tenant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Get payment processing analytics"""
        query = db.query(PaymentTransaction).filter(PaymentTransaction.tenant_id == tenant_id)

        if start_date:
            query = query.filter(PaymentTransaction.created_at >= start_date)
        if end_date:
            query = query.filter(PaymentTransaction.created_at <= end_date)

        transactions = query.all()

        if not transactions:
            return {
                "total_transactions": 0,
                "successful_transactions": 0,
                "failed_transactions": 0,
                "total_amount": 0,
                "success_rate": 0,
                "payment_method_breakdown": {}
            }

        total_transactions = len(transactions)
        successful_transactions = len([t for t in transactions if t.status == PaymentStatus.SUCCEEDED])
        failed_transactions = total_transactions - successful_transactions
        total_amount = sum(t.amount for t in transactions)
        success_rate = (successful_transactions / total_transactions * 100) if total_transactions > 0 else 0

        # Payment method breakdown
        payment_methods = defaultdict(lambda: {"count": 0, "amount": Decimal('0')})
        for transaction in transactions:
            if transaction.payment_method:
                payment_methods[transaction.payment_method]["count"] += 1
                payment_methods[transaction.payment_method]["amount"] += transaction.amount

        return {
            "total_transactions": total_transactions,
            "successful_transactions": successful_transactions,
            "failed_transactions": failed_transactions,
            "total_amount": float(total_amount),
            "success_rate": round(success_rate, 2),
            "payment_method_breakdown": {
                method: {"count": data["count"], "amount": float(data["amount"])}
                for method, data in payment_methods.items()
            }
        }

    def get_recurring_donation_metrics(
        self,
        db: Session,
        tenant_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Get recurring donation metrics"""
        # Get recurring donations (simplified approach)
        query = db.query(Donation).filter(
            Donation.tenant_id == tenant_id,
            Donation.donation_type == DonationType.RECURRING
        )

        if start_date:
            query = query.filter(Donation.created_at >= start_date)
        if end_date:
            query = query.filter(Donation.created_at <= end_date)

        recurring_donations = query.all()

        if not recurring_donations:
            return {
                "total_recurring_donations": 0,
                "active_recurring_donations": 0,
                "monthly_recurring_amount": 0,
                "annual_recurring_projection": 0
            }

        # Count unique recurring donors
        unique_recurring_donors = len(set(d.donor_id for d in recurring_donations))
        active_recurring = len([d for d in recurring_donations if d.status == DonationStatus.COMPLETED])

        # Calculate monthly recurring amount (simplified)
        monthly_amount = sum(d.amount for d in recurring_donations if d.status == DonationStatus.COMPLETED)
        annual_projection = monthly_amount * 12

        return {
            "total_recurring_donations": len(recurring_donations),
            "active_recurring_donations": active_recurring,
            "unique_recurring_donors": unique_recurring_donors,
            "monthly_recurring_amount": float(monthly_amount),
            "annual_recurring_projection": float(annual_projection)
        }

    def generate_financial_report(
        self,
        db: Session,
        tenant_id: int,
        report_type: str,
        start_date: date,
        end_date: date
    ) -> Dict[str, Any]:
        """Generate comprehensive financial report"""
        report_data = {
            "report_type": report_type,
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            },
            "generated_at": datetime.now().isoformat(),
            "summary": self.get_donation_summary(db, tenant_id, start_date, end_date),
            "donation_types": self.get_donation_type_breakdown(db, tenant_id, start_date, end_date),
            "categories": self.get_category_analytics(db, tenant_id, start_date, end_date),
            "campaigns": self.get_campaign_analytics(db, tenant_id, start_date, end_date),
            "donors": self.get_donor_analytics(db, tenant_id, start_date, end_date),
            "payments": self.get_payment_analytics(db, tenant_id, start_date, end_date),
            "recurring": self.get_recurring_donation_metrics(db, tenant_id, start_date, end_date)
        }

        return report_data

    def export_to_csv(self, data: List[Dict[str, Any]], columns: List[str]) -> str:
        """Export data to CSV format"""
        import csv
        import io

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()

        for row in data:
            writer.writerow({col: row.get(col, "") for col in columns})

        return output.getvalue()

    def export_to_json(self, data: Any) -> str:
        """Export data to JSON format"""
        return json.dumps(data, indent=2, default=str)


financial_aggregator = FinancialAggregator()