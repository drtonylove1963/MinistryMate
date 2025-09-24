from typing import List, Optional, Dict, Any
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.database import get_db, get_current_tenant_id
from app.core.security import get_current_user
from app.models.user import User
from app.models.financial import FinancialReport, TaxReceipt, DonationSummary, FinancialMetric
from app.schemas.financial import (
    FinancialReportRequest, FinancialReportResponse, FinancialReportListResponse,
    TaxReceiptRequest, TaxReceiptResponse, TaxReceiptListResponse,
    DonationAnalytics, CategoryAnalytics, CampaignAnalytics, GatewayAnalytics,
    ReportFilters, TaxReceiptFilters, FinancialAnalyticsResponse
)
from app.crud.base import CRUDBase
from app.models.donation import Donation, DonationCategory, DonationCampaign
from app.models.payment import PaymentTransaction, PaymentGateway

router = APIRouter()

# CRUD for Financial Reports
class FinancialReportCRUD(CRUDBase[FinancialReport, FinancialReportRequest, FinancialReportResponse]):
    def get_with_filters(self, db: Session, *, filters: ReportFilters, skip: int = 0, limit: int = 100):
        query = db.query(self.model)

        if filters.report_type:
            query = query.filter(self.model.report_type == filters.report_type)
        if filters.status:
            query = query.filter(self.model.status == filters.status)
        if filters.format:
            query = query.filter(self.model.format == filters.format)
        if filters.generated_by:
            query = query.filter(self.model.generated_by == filters.generated_by)
        if filters.date_from:
            query = query.filter(self.model.created_at >= filters.date_from)
        if filters.date_to:
            query = query.filter(self.model.created_at <= filters.date_to)
        if filters.is_public is not None:
            query = query.filter(self.model.is_public == filters.is_public)
        if filters.access_level:
            query = query.filter(self.model.access_level == filters.access_level)

        total = query.count()
        reports = query.offset(skip).limit(limit).all()
        return reports, total

financial_report_crud = FinancialReportCRUD(FinancialReport)

# CRUD for Tax Receipts
class TaxReceiptCRUD(CRUDBase[TaxReceipt, TaxReceiptRequest, TaxReceiptResponse]):
    def get_with_filters(self, db: Session, *, filters: TaxReceiptFilters, skip: int = 0, limit: int = 100):
        query = db.query(self.model)

        if filters.donor_id:
            query = query.filter(self.model.donor_id == filters.donor_id)
        if filters.receipt_year:
            query = query.filter(self.model.receipt_year == filters.receipt_year)
        if filters.status:
            query = query.filter(self.model.status == filters.status)
        if filters.generated_by:
            query = query.filter(self.model.generated_by == filters.generated_by)
        if filters.date_from:
            query = query.filter(self.model.generated_at >= filters.date_from)
        if filters.date_to:
            query = query.filter(self.model.generated_at <= filters.date_to)
        if filters.delivery_method:
            query = query.filter(self.model.delivery_method == filters.delivery_method)
        if filters.is_business is not None:
            query = query.filter(self.model.is_business == filters.is_business)

        total = query.count()
        receipts = query.offset(skip).limit(limit).all()
        return receipts, total

tax_receipt_crud = TaxReceiptCRUD(TaxReceipt)

# Financial Report Endpoints
@router.post("/reports", response_model=FinancialReportResponse, status_code=status.HTTP_201_CREATED)
def create_financial_report(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    report_in: FinancialReportRequest
):
    """
    Create a new financial report.
    """
    report_data = report_in.dict()
    report_data["tenant_id"] = tenant_id
    report_data["generated_by"] = current_user.id

    # Set initial status
    report_data["status"] = "generating"
    report_data["generated_at"] = datetime.utcnow()

    report = financial_report_crud.create(db, obj_in=report_data)

    # TODO: Trigger async report generation task
    # from app.tasks.financial_tasks import generate_financial_report
    # generate_financial_report.delay(report.id)

    return report

@router.get("/reports/{report_id}", response_model=FinancialReportResponse)
def get_financial_report(
    report_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific financial report.
    """
    report = financial_report_crud.get(db, id=report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial report not found"
        )

    if report.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return report

@router.get("/reports", response_model=FinancialReportListResponse)
def list_financial_reports(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    report_type: Optional[str] = Query(None, description="Filter by report type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    format: Optional[str] = Query(None, description="Filter by format"),
    date_from: Optional[date] = Query(None, description="Filter from date"),
    date_to: Optional[date] = Query(None, description="Filter to date"),
    is_public: Optional[bool] = Query(None, description="Filter by public status")
):
    """
    List financial reports with filtering.
    """
    filters = ReportFilters(
        report_type=report_type,
        status=status,
        format=format,
        date_from=date_from,
        date_to=date_to,
        is_public=is_public
    )

    reports, total = financial_report_crud.get_with_filters(
        db, filters=filters, skip=skip, limit=limit
    )

    # Filter by tenant
    reports = [r for r in reports if r.tenant_id == tenant_id]
    total = len(reports)

    return FinancialReportListResponse(
        reports=reports,
        total=total,
        page=skip // limit + 1,
        size=limit
    )

# Tax Receipt Endpoints
@router.post("/tax/receipts", response_model=TaxReceiptResponse, status_code=status.HTTP_201_CREATED)
def create_tax_receipt(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    receipt_in: TaxReceiptRequest
):
    """
    Create a new tax receipt.
    """
    receipt_data = receipt_in.dict()
    receipt_data["tenant_id"] = tenant_id
    receipt_data["generated_by"] = current_user.id

    # Generate receipt number
    receipt_number = f"TAX-{datetime.now().strftime('%Y%m%d')}-{receipt_data['donor_id']}"
    receipt_data["receipt_number"] = receipt_number

    receipt = tax_receipt_crud.create(db, obj_in=receipt_data)

    # TODO: Trigger async receipt generation task
    # from app.tasks.financial_tasks import generate_tax_receipt
    # generate_tax_receipt.delay(receipt.id)

    return receipt

@router.get("/tax/receipts/{receipt_id}", response_model=TaxReceiptResponse)
def get_tax_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific tax receipt.
    """
    receipt = tax_receipt_crud.get(db, id=receipt_id)
    if not receipt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tax receipt not found"
        )

    if receipt.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return receipt

@router.get("/tax/receipts", response_model=TaxReceiptListResponse)
def list_tax_receipts(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    donor_id: Optional[int] = Query(None, description="Filter by donor"),
    receipt_year: Optional[int] = Query(None, description="Filter by tax year"),
    status: Optional[str] = Query(None, description="Filter by status"),
    delivery_method: Optional[str] = Query(None, description="Filter by delivery method"),
    date_from: Optional[date] = Query(None, description="Filter from date"),
    date_to: Optional[date] = Query(None, description="Filter to date")
):
    """
    List tax receipts with filtering.
    """
    filters = TaxReceiptFilters(
        donor_id=donor_id,
        receipt_year=receipt_year,
        status=status,
        delivery_method=delivery_method,
        date_from=date_from,
        date_to=date_to
    )

    receipts, total = tax_receipt_crud.get_with_filters(
        db, filters=filters, skip=skip, limit=limit
    )

    # Filter by tenant
    receipts = [r for r in receipts if r.tenant_id == tenant_id]
    total = len(receipts)

    # Calculate total amount
    total_amount = sum(r.total_amount for r in receipts)

    return TaxReceiptListResponse(
        receipts=receipts,
        total=total,
        page=skip // limit + 1,
        size=limit,
        total_amount=total_amount
    )

# Analytics Endpoints
@router.get("/analytics", response_model=FinancialAnalyticsResponse)
def get_financial_analytics(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    date_from: Optional[date] = Query(None, description="Analytics start date"),
    date_to: Optional[date] = Query(None, description="Analytics end date")
):
    """
    Get comprehensive financial analytics.
    """
    # Base query for donations
    query = db.query(Donation).filter(Donation.tenant_id == tenant_id)

    if date_from:
        query = query.filter(Donation.created_at >= date_from)
    if date_to:
        query = query.filter(Donation.created_at <= date_to)

    donations = query.all()

    # Calculate donation analytics
    if donations:
        total_amount = sum(d.amount for d in donations)
        total_donations = len(donations)
        avg_donation = total_amount / total_donations if total_donations > 0 else 0
        largest_donation = max(d.amount for d in donations)
        smallest_donation = min(d.amount for d in donations)

        # Get unique donors
        unique_donors = len(set(d.donor_id for d in donations))

        donation_analytics = DonationAnalytics(
            total_donations=total_donations,
            total_amount=total_amount,
            tax_deductible_amount=sum(d.amount for d in donations if d.is_tax_deductible),
            average_donation=avg_donation,
            largest_donation=largest_donation,
            smallest_donation=smallest_donation,
            unique_donors=unique_donors,
            currency="USD"
        )
    else:
        donation_analytics = DonationAnalytics()

    # Category analytics
    category_analytics = []
    categories = db.query(DonationCategory).filter(DonationCategory.tenant_id == tenant_id).all()

    for category in categories:
        category_donations = [d for d in donations if d.category_id == category.id]
        if category_donations:
            category_total = sum(d.amount for d in category_donations)
            category_analytics.append(CategoryAnalytics(
                category_id=category.id,
                category_name=category.name,
                donation_count=len(category_donations),
                total_amount=category_total,
                tax_deductible_amount=sum(d.amount for d in category_donations if d.is_tax_deductible),
                average_donation=category_total / len(category_donations),
                percentage=float(category_total / total_amount * 100) if total_amount > 0 else 0
            ))

    # Campaign analytics
    campaign_analytics = []
    campaigns = db.query(DonationCampaign).filter(DonationCampaign.tenant_id == tenant_id).all()

    for campaign in campaigns:
        campaign_donations = [d for d in donations if d.campaign_id == campaign.id]
        if campaign_donations:
            campaign_total = sum(d.amount for d in campaign_donations)
            progress = float(campaign_total / campaign.goal_amount * 100) if campaign.goal_amount else 0

            campaign_analytics.append(CampaignAnalytics(
                campaign_id=campaign.id,
                campaign_name=campaign.name,
                donation_count=len(campaign_donations),
                total_amount=campaign_total,
                goal_amount=campaign.goal_amount,
                progress_percentage=progress,
                is_active=campaign.is_active,
                featured=campaign.featured
            ))

    # Gateway analytics
    gateway_analytics = []
    gateways = db.query(PaymentTransaction.gateway).filter(
        PaymentTransaction.tenant_id == tenant_id
    ).distinct().all()

    for gateway in gateways:
        gateway_transactions = db.query(PaymentTransaction).filter(
            and_(
                PaymentTransaction.tenant_id == tenant_id,
                PaymentTransaction.gateway == gateway[0]
            )
        ).all()

        if gateway_transactions:
            total_amount = sum(t.amount for t in gateway_transactions)
            successful = len([t for t in gateway_transactions if t.status.value == "completed"])
            failed = len([t for t in gateway_transactions if t.status.value == "failed"])
            success_rate = float(successful / len(gateway_transactions) * 100) if gateway_transactions else 0

            gateway_analytics.append(GatewayAnalytics(
                gateway=gateway[0],
                total_transactions=len(gateway_transactions),
                total_amount=total_amount,
                successful_transactions=successful,
                failed_transactions=failed,
                success_rate=success_rate,
                average_transaction_amount=total_amount / len(gateway_transactions),
                total_fees=sum(t.gateway_fee or 0 for t in gateway_transactions),
                net_amount=sum(t.net_amount or t.amount for t in gateway_transactions)
            ))

    return FinancialAnalyticsResponse(
        donation_analytics=donation_analytics,
        category_analytics=category_analytics,
        campaign_analytics=campaign_analytics,
        gateway_analytics=gateway_analytics,
        monthly_trends={},
        geographic_breakdown={},
        donor_trends={},
        generated_at=datetime.utcnow()
    )