from typing import Dict, Any, List, Optional
from datetime import datetime, date, timedelta
from decimal import Decimal
import logging

from celery import current_task
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from app.tasks.celery import celery_app
from app.database import get_db
from app.models.donation import Donation, DonationStatus, DonationType, DonationCampaign, DonationCategory
from app.models.financial import FinancialReport, TaxReceipt, DonationSummary, FinancialMetric
from app.models.user import User
from app.core.financial import financial_aggregator
from app.core.receipts import receipt_generator

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def generate_daily_reports(self, report_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate daily financial reports.
    """
    if report_date is None:
        report_date = date.today() - timedelta(days=1)

    logger.info(f"Starting daily report generation for {report_date}")

    try:
        db = next(get_db())

        generated_reports = []
        errors = []

        # Get all active tenants
        tenants = db.query(User.tenant_id).distinct().all()

        for tenant in tenants:
            try:
                # Generate daily donation summary
                summary = generate_daily_donation_summary(tenant.tenant_id, report_date, db)
                if summary:
                    generated_reports.append(f"daily_summary_{tenant.tenant_id}")

                # Generate daily financial report
                report = generate_daily_financial_report(tenant.tenant_id, report_date, db)
                if report:
                    generated_reports.append(f"daily_financial_{tenant.tenant_id}")

            except Exception as e:
                errors.append(f"Error generating reports for tenant {tenant.tenant_id}: {str(e)}")
                logger.error(f"Error generating daily reports for tenant {tenant.tenant_id}: {str(e)}")

        # Update task progress
        current_task.update_state(
            state='PROGRESS',
            meta={'generated': len(generated_reports), 'errors': len(errors), 'tenants': len(tenants)}
        )

        logger.info(f"Daily report generation completed: {len(generated_reports)} reports generated, {len(errors)} errors")

        return {
            'status': 'completed',
            'report_date': report_date.isoformat(),
            'generated_reports': generated_reports,
            'errors': errors,
            'tenants_processed': len(tenants)
        }

    except Exception as e:
        logger.error(f"Error in daily report generation: {str(e)}")
        raise self.retry(exc=e, countdown=300)


def generate_daily_donation_summary(tenant_id: int, report_date: date, db: Session) -> Optional[DonationSummary]:
    """Generate daily donation summary for a tenant"""

    try:
        # Get donations for the day
        start_date = datetime.combine(report_date, datetime.min.time())
        end_date = datetime.combine(report_date, datetime.max.time())

        donations = db.query(Donation).filter(
            and_(
                Donation.tenant_id == tenant_id,
                Donation.created_at >= start_date,
                Donation.created_at <= end_date
            )
        ).all()

        if not donations:
            return None

        # Calculate aggregates
        total_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED)
        tax_deductible_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and d.is_tax_deductible)
        average_donation = total_amount / len([d for d in donations if d.status == DonationStatus.COMPLETED]) if donations else 0

        # Count new vs returning donors
        donor_counts = {}
        for donation in donations:
            if donation.status == DonationStatus.COMPLETED:
                donor_counts[donation.donor_id] = donor_counts.get(donation.donor_id, 0) + 1

        new_donor_count = len([count for count in donor_counts.values() if count == 1])
        returning_donor_count = len(donor_counts) - new_donor_count

        new_donor_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and donor_counts.get(d.donor_id, 0) == 1)
        returning_donor_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and donor_counts.get(d.donor_id, 0) > 1)

        # Create or update summary
        summary = DonationSummary(
            tenant_id=tenant_id,
            summary_date=report_date,
            summary_type='daily',
            total_donations=len([d for d in donations if d.status == DonationStatus.COMPLETED]),
            total_amount=total_amount,
            tax_deductible_amount=tax_deductible_amount,
            average_donation=average_donation,
            new_donor_count=new_donor_count,
            new_donor_amount=new_donor_amount,
            returning_donor_count=returning_donor_count,
            returning_donor_amount=returning_donor_amount,
            recurring_count=len([d for d in donations if d.donation_type == DonationType.RECURRING and d.status == DonationStatus.COMPLETED]),
            recurring_amount=sum(d.amount for d in donations if d.donation_type == DonationType.RECURRING and d.status == DonationStatus.COMPLETED)
        )

        db.merge(summary)
        db.commit()

        logger.info(f"Generated daily donation summary for tenant {tenant_id}, date {report_date}")
        return summary

    except Exception as e:
        logger.error(f"Error generating daily donation summary for tenant {tenant_id}: {str(e)}")
        return None


def generate_daily_financial_report(tenant_id: int, report_date: date, db: Session) -> Optional[FinancialReport]:
    """Generate daily financial report for a tenant"""

    try:
        # Generate report data
        report_data = financial_aggregator.generate_financial_report(
            db=db,
            tenant_id=tenant_id,
            report_type='donation_summary',
            start_date=report_date,
            end_date=report_date
        )

        # Create report record
        report = FinancialReport(
            tenant_id=tenant_id,
            report_type='donation_summary',
            title=f"Daily Donation Summary - {report_date}",
            description=f"Daily donation summary report for {report_date}",
            format='json',
            status='completed',
            start_date=report_date,
            end_date=report_date,
            generated_by=1,  # System user
            generated_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
            config=report_data.get('config', {}),
            filters=report_data.get('filters', {}),
            report_metadata=report_data,
            record_count=report_data.get('summary', {}).get('total_donations', 0),
            total_amount=report_data.get('summary', {}).get('total_amount', 0),
            is_public=False,
            access_level='admin',
            retention_days=365
        )

        db.add(report)
        db.commit()

        logger.info(f"Generated daily financial report for tenant {tenant_id}, date {report_date}")
        return report

    except Exception as e:
        logger.error(f"Error generating daily financial report for tenant {tenant_id}: {str(e)}")
        return None


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def generate_weekly_reports(self, report_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate weekly financial reports.
    """
    if report_date is None:
        report_date = date.today() - timedelta(days=7)

    logger.info(f"Starting weekly report generation for week ending {report_date}")

    try:
        db = next(get_db())

        generated_reports = []
        errors = []

        # Get all active tenants
        tenants = db.query(User.tenant_id).distinct().all()

        for tenant in tenants:
            try:
                # Generate weekly summary
                start_date = report_date - timedelta(days=6)  # 7 days total

                summary = generate_weekly_donation_summary(tenant.tenant_id, start_date, report_date, db)
                if summary:
                    generated_reports.append(f"weekly_summary_{tenant.tenant_id}")

                # Generate weekly analytics report
                report = generate_weekly_analytics_report(tenant.tenant_id, start_date, report_date, db)
                if report:
                    generated_reports.append(f"weekly_analytics_{tenant.tenant_id}")

            except Exception as e:
                errors.append(f"Error generating weekly reports for tenant {tenant.tenant_id}: {str(e)}")
                logger.error(f"Error generating weekly reports for tenant {tenant.tenant_id}: {str(e)}")

        logger.info(f"Weekly report generation completed: {len(generated_reports)} reports generated, {len(errors)} errors")

        return {
            'status': 'completed',
            'report_date': report_date.isoformat(),
            'generated_reports': generated_reports,
            'errors': errors,
            'tenants_processed': len(tenants)
        }

    except Exception as e:
        logger.error(f"Error in weekly report generation: {str(e)}")
        raise self.retry(exc=e, countdown=300)


def generate_weekly_donation_summary(tenant_id: int, start_date: date, end_date: date, db: Session) -> Optional[DonationSummary]:
    """Generate weekly donation summary for a tenant"""

    try:
        # Get donations for the week
        start_datetime = datetime.combine(start_date, datetime.min.time())
        end_datetime = datetime.combine(end_date, datetime.max.time())

        donations = db.query(Donation).filter(
            and_(
                Donation.tenant_id == tenant_id,
                Donation.created_at >= start_datetime,
                Donation.created_at <= end_datetime
            )
        ).all()

        if not donations:
            return None

        # Calculate aggregates (similar to daily summary)
        total_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED)
        tax_deductible_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and d.is_tax_deductible)
        average_donation = total_amount / len([d for d in donations if d.status == DonationStatus.COMPLETED]) if donations else 0

        # Count new vs returning donors
        donor_counts = {}
        for donation in donations:
            if donation.status == DonationStatus.COMPLETED:
                donor_counts[donation.donor_id] = donor_counts.get(donor.donor_id, 0) + 1

        new_donor_count = len([count for count in donor_counts.values() if count == 1])
        returning_donor_count = len(donor_counts) - new_donor_count

        new_donor_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and donor_counts.get(d.donor_id, 0) == 1)
        returning_donor_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and donor_counts.get(d.donor_id, 0) > 1)

        # Calculate growth rate
        previous_week_start = start_date - timedelta(days=7)
        previous_week_end = end_date - timedelta(days=7)

        previous_donations = db.query(Donation).filter(
            and_(
                Donation.tenant_id == tenant_id,
                Donation.created_at >= datetime.combine(previous_week_start, datetime.min.time()),
                Donation.created_at <= datetime.combine(previous_week_end, datetime.max.time())
            )
        ).all()

        previous_total = sum(d.amount for d in previous_donations if d.status == DonationStatus.COMPLETED)
        growth_rate = ((total_amount - previous_total) / previous_total * 100) if previous_total > 0 else 0

        # Create summary
        summary = DonationSummary(
            tenant_id=tenant_id,
            summary_date=end_date,
            summary_type='weekly',
            total_donations=len([d for d in donations if d.status == DonationStatus.COMPLETED]),
            total_amount=total_amount,
            tax_deductible_amount=tax_deductible_amount,
            average_donation=average_donation,
            new_donor_count=new_donor_count,
            new_donor_amount=new_donor_amount,
            returning_donor_count=returning_donor_count,
            returning_donor_amount=returning_donor_amount,
            recurring_count=len([d for d in donations if d.donation_type == DonationType.RECURRING and d.status == DonationStatus.COMPLETED]),
            recurring_amount=sum(d.amount for d in donations if d.donation_type == DonationType.RECURRING and d.status == DonationStatus.COMPLETED),
            growth_rate=growth_rate,
            retention_rate=(returning_donor_count / len(donor_counts) * 100) if donor_counts else 0
        )

        db.merge(summary)
        db.commit()

        logger.info(f"Generated weekly donation summary for tenant {tenant_id}, week ending {end_date}")
        return summary

    except Exception as e:
        logger.error(f"Error generating weekly donation summary for tenant {tenant_id}: {str(e)}")
        return None


def generate_weekly_analytics_report(tenant_id: int, start_date: date, end_date: date, db: Session) -> Optional[FinancialReport]:
    """Generate weekly analytics report for a tenant"""

    try:
        # Generate comprehensive analytics report
        report_data = financial_aggregator.generate_financial_report(
            db=db,
            tenant_id=tenant_id,
            report_type='donor_analytics',
            start_date=start_date,
            end_date=end_date
        )

        # Create report record
        report = FinancialReport(
            tenant_id=tenant_id,
            report_type='donor_analytics',
            title=f"Weekly Donor Analytics - {start_date} to {end_date}",
            description=f"Comprehensive donor analytics report for week {start_date} to {end_date}",
            format='json',
            status='completed',
            start_date=start_date,
            end_date=end_date,
            generated_by=1,  # System user
            generated_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
            config=report_data.get('config', {}),
            filters=report_data.get('filters', {}),
            report_metadata=report_data,
            record_count=report_data.get('donors', {}).get('total_donors', 0),
            total_amount=report_data.get('summary', {}).get('total_amount', 0),
            is_public=False,
            access_level='admin',
            retention_days=365
        )

        db.add(report)
        db.commit()

        logger.info(f"Generated weekly analytics report for tenant {tenant_id}, week {start_date} to {end_date}")
        return report

    except Exception as e:
        logger.error(f"Error generating weekly analytics report for tenant {tenant_id}: {str(e)}")
        return None


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def generate_monthly_reports(self, report_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate monthly financial reports and tax receipts.
    """
    if report_date is None:
        report_date = date.today().replace(day=1) - timedelta(days=1)  # Last day of previous month

    logger.info(f"Starting monthly report generation for {report_date.strftime('%Y-%m')}")

    try:
        db = next(get_db())

        generated_reports = []
        generated_receipts = []
        errors = []

        # Get all active tenants
        tenants = db.query(User.tenant_id).distinct().all()

        for tenant in tenants:
            try:
                # Generate monthly summary
                start_date = report_date.replace(day=1)
                summary = generate_monthly_donation_summary(tenant.tenant_id, start_date, report_date, db)
                if summary:
                    generated_reports.append(f"monthly_summary_{tenant.tenant_id}")

                # Generate monthly financial report
                report = generate_monthly_financial_report(tenant.tenant_id, start_date, report_date, db)
                if report:
                    generated_reports.append(f"monthly_financial_{tenant.tenant_id}")

                # Generate tax receipts for the year
                if report_date.month == 12:  # December
                    receipts = generate_annual_tax_receipts(tenant.tenant_id, report_date.year, db)
                    generated_receipts.extend(receipts)

            except Exception as e:
                errors.append(f"Error generating monthly reports for tenant {tenant.tenant_id}: {str(e)}")
                logger.error(f"Error generating monthly reports for tenant {tenant.tenant_id}: {str(e)}")

        logger.info(f"Monthly report generation completed: {len(generated_reports)} reports, {len(generated_receipts)} receipts, {len(errors)} errors")

        return {
            'status': 'completed',
            'report_date': report_date.isoformat(),
            'generated_reports': generated_reports,
            'generated_receipts': generated_receipts,
            'errors': errors,
            'tenants_processed': len(tenants)
        }

    except Exception as e:
        logger.error(f"Error in monthly report generation: {str(e)}")
        raise self.retry(exc=e, countdown=300)


def generate_monthly_donation_summary(tenant_id: int, start_date: date, end_date: date, db: Session) -> Optional[DonationSummary]:
    """Generate monthly donation summary for a tenant"""

    try:
        # Get donations for the month
        start_datetime = datetime.combine(start_date, datetime.min.time())
        end_datetime = datetime.combine(end_date, datetime.max.time())

        donations = db.query(Donation).filter(
            and_(
                Donation.tenant_id == tenant_id,
                Donation.created_at >= start_datetime,
                Donation.created_at <= end_datetime
            )
        ).all()

        if not donations:
            return None

        # Calculate aggregates (similar to weekly summary)
        total_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED)
        tax_deductible_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and d.is_tax_deductible)
        average_donation = total_amount / len([d for d in donations if d.status == DonationStatus.COMPLETED]) if donations else 0

        # Count new vs returning donors
        donor_counts = {}
        for donation in donations:
            if donation.status == DonationStatus.COMPLETED:
                donor_counts[donation.donor_id] = donor_counts.get(donor.donor_id, 0) + 1

        new_donor_count = len([count for count in donor_counts.values() if count == 1])
        returning_donor_count = len(donor_counts) - new_donor_count

        new_donor_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and donor_counts.get(d.donor_id, 0) == 1)
        returning_donor_amount = sum(d.amount for d in donations if d.status == DonationStatus.COMPLETED and donor_counts.get(d.donor_id, 0) > 1)

        # Calculate growth rate
        previous_month_start = (start_date - timedelta(days=32)).replace(day=1)
        previous_month_end = start_date - timedelta(days=1)

        previous_donations = db.query(Donation).filter(
            and_(
                Donation.tenant_id == tenant_id,
                Donation.created_at >= datetime.combine(previous_month_start, datetime.min.time()),
                Donation.created_at <= datetime.combine(previous_month_end, datetime.max.time())
            )
        ).all()

        previous_total = sum(d.amount for d in previous_donations if d.status == DonationStatus.COMPLETED)
        growth_rate = ((total_amount - previous_total) / previous_total * 100) if previous_total > 0 else 0

        # Create summary
        summary = DonationSummary(
            tenant_id=tenant_id,
            summary_date=end_date,
            summary_type='monthly',
            total_donations=len([d for d in donations if d.status == DonationStatus.COMPLETED]),
            total_amount=total_amount,
            tax_deductible_amount=tax_deductible_amount,
            average_donation=average_donation,
            new_donor_count=new_donor_count,
            new_donor_amount=new_donor_amount,
            returning_donor_count=returning_donor_count,
            returning_donor_amount=returning_donor_amount,
            recurring_count=len([d for d in donations if d.donation_type == DonationType.RECURRING and d.status == DonationStatus.COMPLETED]),
            recurring_amount=sum(d.amount for d in donations if d.donation_type == DonationType.RECURRING and d.status == DonationStatus.COMPLETED),
            growth_rate=growth_rate,
            retention_rate=(returning_donor_count / len(donor_counts) * 100) if donor_counts else 0
        )

        db.merge(summary)
        db.commit()

        logger.info(f"Generated monthly donation summary for tenant {tenant_id}, month {end_date.strftime('%Y-%m')}")
        return summary

    except Exception as e:
        logger.error(f"Error generating monthly donation summary for tenant {tenant_id}: {str(e)}")
        return None


def generate_monthly_financial_report(tenant_id: int, start_date: date, end_date: date, db: Session) -> Optional[FinancialReport]:
    """Generate monthly financial report for a tenant"""

    try:
        # Generate comprehensive financial report
        report_data = financial_aggregator.generate_financial_report(
            db=db,
            tenant_id=tenant_id,
            report_type='annual_report',
            start_date=start_date,
            end_date=end_date
        )

        # Create report record
        report = FinancialReport(
            tenant_id=tenant_id,
            report_type='annual_report',
            title=f"Monthly Financial Report - {start_date.strftime('%Y-%m')}",
            description=f"Comprehensive monthly financial report for {start_date.strftime('%Y-%m')}",
            format='json',
            status='completed',
            start_date=start_date,
            end_date=end_date,
            generated_by=1,  # System user
            generated_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
            config=report_data.get('config', {}),
            filters=report_data.get('filters', {}),
            report_metadata=report_data,
            record_count=report_data.get('summary', {}).get('total_donations', 0),
            total_amount=report_data.get('summary', {}).get('total_amount', 0),
            is_public=False,
            access_level='admin',
            retention_days=365
        )

        db.add(report)
        db.commit()

        logger.info(f"Generated monthly financial report for tenant {tenant_id}, month {start_date.strftime('%Y-%m')}")
        return report

    except Exception as e:
        logger.error(f"Error generating monthly financial report for tenant {tenant_id}: {str(e)}")
        return None


def generate_annual_tax_receipts(tenant_id: int, year: int, db: Session) -> List[str]:
    """Generate annual tax receipts for all eligible donors"""

    generated_receipts = []

    try:
        # Get all donors who made tax-deductible donations during the year
        donors_with_donations = db.query(Donation.donor_id).filter(
            and_(
                Donation.tenant_id == tenant_id,
                Donation.is_tax_deductible == True,
                Donation.status == DonationStatus.COMPLETED,
                func.extract('year', Donation.created_at) == year
            )
        ).distinct().all()

        for donor_data in donors_with_donations:
            donor_id = donor_data[0]

            try:
                # Get all tax-deductible donations for the donor
                donations = db.query(Donation).filter(
                    and_(
                        Donation.tenant_id == tenant_id,
                        Donation.donor_id == donor_id,
                        Donation.is_tax_deductible == True,
                        Donation.status == DonationStatus.COMPLETED,
                        func.extract('year', Donation.created_at) == year
                    )
                ).all()

                if not donations:
                    continue

                # Check if receipt already exists
                existing_receipt = db.query(TaxReceipt).filter(
                    and_(
                        TaxReceipt.tenant_id == tenant_id,
                        TaxReceipt.donor_id == donor_id,
                        TaxReceipt.receipt_year == year
                    )
                ).first()

                if existing_receipt:
                    continue

                # Generate receipt
                total_amount = sum(d.amount for d in donations)

                receipt = TaxReceipt(
                    tenant_id=tenant_id,
                    receipt_number=f"TAX-{year}-{donor_id:06d}",
                    receipt_year=year,
                    donor_id=donor_id,
                    donor_name=f"{donations[0].donor.first_name} {donations[0].donor.last_name}",
                    donor_address=donations[0].donor.address,
                    donor_city=donations[0].donor.city,
                    donor_state_province=donations[0].donor.state,
                    donor_postal_code=donations[0].donor.postal_code,
                    donor_country=donations[0].donor.country,
                    total_amount=total_amount,
                    currency=donations[0].currency,
                    tax_deductible_amount=total_amount,
                    generated_by=1,  # System user
                    generated_at=datetime.utcnow(),
                    status='generated'
                )

                db.add(receipt)
                db.commit()

                generated_receipts.append(receipt.receipt_number)
                logger.info(f"Generated tax receipt {receipt.receipt_number} for donor {donor_id}")

            except Exception as e:
                logger.error(f"Error generating tax receipt for donor {donor_id}: {str(e)}")

        return generated_receipts

    except Exception as e:
        logger.error(f"Error generating annual tax receipts for tenant {tenant_id}: {str(e)}")
        return []