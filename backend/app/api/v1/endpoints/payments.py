from typing import List, Optional, Dict, Any
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.database import get_db, get_current_tenant_id
from app.core.security import get_current_user
from app.models.user import User
from app.models.payment import (
    PaymentMethod, PaymentTransaction, PaymentWebhook, PaymentRefund,
    PaymentMethodType, PaymentMethodStatus, PaymentGateway,
    PaymentTransactionStatus, PaymentRefundStatus
)
from app.schemas.payment import (
    PaymentMethodCreate, PaymentMethodUpdate, PaymentMethodResponse,
    PaymentTransactionCreate, PaymentTransactionUpdate, PaymentTransactionResponse,
    PaymentWebhookCreate, PaymentWebhookUpdate, PaymentWebhookResponse,
    PaymentRefundCreate, PaymentRefundUpdate, PaymentRefundResponse,
    PaymentMethodListFilter, PaymentTransactionListFilter, PaymentRefundListFilter,
    PaymentMethodAnalytics, PaymentGatewayAnalytics, PaymentRiskAnalytics, PaymentSummary
)
from app.crud.payment import (
    payment_method_crud, payment_transaction_crud,
    payment_webhook_crud, payment_refund_crud
)

router = APIRouter()

# Payment Method Endpoints
@router.post("/methods", response_model=PaymentMethodResponse, status_code=status.HTTP_201_CREATED)
def create_payment_method(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    method_in: PaymentMethodCreate
):
    """
    Create a new payment method.
    """
    # Validate user belongs to tenant
    if method_in.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only create payment methods for yourself"
        )

    # Check if this is the first payment method for the user
    existing_methods = payment_method_crud.get_by_user(db, user_id=method_in.user_id)
    if not existing_methods:
        method_in.is_default = True

    payment_method = payment_method_crud.create(db, obj_in=method_in)

    # If set as default, update other payment methods
    if payment_method.is_default:
        payment_method_crud.set_default(db, payment_method=payment_method)

    return payment_method

@router.get("/methods/{method_id}", response_model=PaymentMethodResponse)
def get_payment_method(
    method_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific payment method.
    """
    payment_method = payment_method_crud.get(db, id=method_id)
    if not payment_method:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment method not found"
        )

    # Users can only access their own payment methods or admins can access any
    if payment_method.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    if payment_method.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return payment_method

@router.put("/methods/{method_id}", response_model=PaymentMethodResponse)
def update_payment_method(
    method_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    method_in: PaymentMethodUpdate
):
    """
    Update a payment method.
    """
    payment_method = payment_method_crud.get(db, id=method_id)
    if not payment_method:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment method not found"
        )

    # Users can only update their own payment methods or admins can update any
    if payment_method.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    if payment_method.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    payment_method = payment_method_crud.update(db, db_obj=payment_method, obj_in=method_in)

    # If set as default, update other payment methods
    if method_in.is_default and payment_method.is_default:
        payment_method_crud.set_default(db, payment_method=payment_method)

    return payment_method

@router.get("/methods", response_model=List[PaymentMethodResponse])
def list_payment_methods(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    active_only: bool = Query(True, description="Show only active payment methods"),
    method_type: Optional[str] = Query(None, description="Filter by method type"),
    gateway: Optional[str] = Query(None, description="Filter by gateway"),
    status: Optional[str] = Query(None, description="Filter by status"),
    is_default: Optional[bool] = Query(None, description="Filter by default status"),
    expires_before: Optional[date] = Query(None, description="Filter by expiration date")
):
    """
    List payment methods.
    """
    # Users can only list their own payment methods or admins can list any
    if user_id and user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    filter_user_id = user_id or current_user.id

    # Parse enum values
    method_type_enum = None
    if method_type:
        try:
            method_type_enum = PaymentMethodType(method_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid method type: {method_type}"
            )

    gateway_enum = None
    if gateway:
        try:
            gateway_enum = PaymentGateway(gateway)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid gateway: {gateway}"
            )

    status_enum = None
    if status:
        try:
            status_enum = PaymentMethodStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status}"
            )

    payment_methods = payment_method_crud.get_by_user(
        db, user_id=filter_user_id, active_only=active_only
    )

    # Apply additional filters
    if method_type_enum:
        payment_methods = [pm for pm in payment_methods if pm.method_type == method_type_enum]
    if gateway_enum:
        payment_methods = [pm for pm in payment_methods if pm.gateway == gateway_enum]
    if status_enum:
        payment_methods = [pm for pm in payment_methods if pm.status == status_enum]
    if is_default is not None:
        payment_methods = [pm for pm in payment_methods if pm.is_default == is_default]
    if expires_before:
        payment_methods = [pm for pm in payment_methods if pm.expires_at and pm.expires_at <= expires_before]

    # Filter by tenant
    payment_methods = [pm for pm in payment_methods if pm.tenant_id == tenant_id]

    return payment_methods

@router.delete("/methods/{method_id}")
def delete_payment_method(
    method_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a payment method.
    """
    payment_method = payment_method_crud.get(db, id=method_id)
    if not payment_method:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment method not found"
        )

    # Users can only delete their own payment methods or admins can delete any
    if payment_method.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    if payment_method.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Don't allow deletion of default payment method if user has other methods
    if payment_method.is_default:
        other_methods = payment_method_crud.get_by_user(
            db, user_id=payment_method.user_id, active_only=True
        )
        other_methods = [pm for pm in other_methods if pm.id != payment_method.id]
        if other_methods:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete default payment method. Set another as default first."
            )

    payment_method_crud.remove(db, id=method_id)
    return {"message": "Payment method deleted successfully"}

# Payment Transaction Endpoints
@router.post("/transactions", response_model=PaymentTransactionResponse, status_code=status.HTTP_201_CREATED)
def create_payment_transaction(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    transaction_in: PaymentTransactionCreate
):
    """
    Create a new payment transaction.
    """
    # Validate user belongs to tenant
    if transaction_in.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only create transactions for yourself"
        )

    transaction_data = transaction_in.dict()
    transaction_data["tenant_id"] = tenant_id

    transaction = payment_transaction_crud.create(db, obj_in=transaction_data)
    return transaction

@router.get("/transactions/{transaction_id}", response_model=PaymentTransactionResponse)
def get_payment_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific payment transaction.
    """
    transaction = payment_transaction_crud.get(db, id=transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment transaction not found"
        )

    # Users can only access their own transactions or admins can access any
    if transaction.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    if transaction.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return transaction

@router.put("/transactions/{transaction_id}", response_model=PaymentTransactionResponse)
def update_payment_transaction(
    transaction_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    transaction_in: PaymentTransactionUpdate
):
    """
    Update a payment transaction.
    """
    transaction = payment_transaction_crud.get(db, id=transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment transaction not found"
        )

    # Users can only update their own transactions or admins can update any
    if transaction.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    if transaction.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    transaction = payment_transaction_crud.update(
        db, db_obj=transaction, obj_in=transaction_in
    )

    return transaction

@router.get("/transactions", response_model=List[PaymentTransactionResponse])
def list_payment_transactions(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    status: Optional[str] = Query(None, description="Filter by status"),
    gateway: Optional[str] = Query(None, description="Filter by gateway"),
    payment_method_id: Optional[int] = Query(None, description="Filter by payment method"),
    donation_id: Optional[int] = Query(None, description="Filter by donation"),
    date_from: Optional[date] = Query(None, description="Filter from date"),
    date_to: Optional[date] = Query(None, description="Filter to date"),
    min_amount: Optional[float] = Query(None, ge=0, description="Minimum amount"),
    max_amount: Optional[float] = Query(None, ge=0, description="Maximum amount"),
    currency: Optional[str] = Query(None, description="Currency code"),
    risk_score_min: Optional[int] = Query(None, ge=0, le=100, description="Minimum risk score"),
    risk_score_max: Optional[int] = Query(None, ge=0, le=100, description="Maximum risk score")
):
    """
    List payment transactions.
    """
    # Users can only list their own transactions or admins can list any
    if user_id and user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    filter_user_id = user_id or current_user.id

    # Parse enum values
    status_enum = None
    if status:
        try:
            status_enum = PaymentTransactionStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status}"
            )

    gateway_enum = None
    if gateway:
        try:
            gateway_enum = PaymentGateway(gateway)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid gateway: {gateway}"
            )

    transactions, total = payment_transaction_crud.get_with_filters(
        db=db,
        tenant_id=tenant_id,
        skip=skip,
        limit=limit,
        status=status_enum,
        gateway=gateway_enum,
        user_id=filter_user_id,
        payment_method_id=payment_method_id,
        donation_id=donation_id,
        date_from=date_from,
        date_to=date_to,
        min_amount=min_amount,
        max_amount=max_amount,
        currency=currency,
        risk_score_min=risk_score_min,
        risk_score_max=risk_score_max
    )

    return transactions

# Webhook Endpoints
@router.post("/webhooks", response_model=PaymentWebhookResponse, status_code=status.HTTP_201_CREATED)
def create_payment_webhook(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    webhook_in: PaymentWebhookCreate
):
    """
    Create a new payment webhook (usually called by payment gateways).
    """
    webhook_data = webhook_in.dict()
    webhook_data["tenant_id"] = tenant_id

    # Check for duplicate webhook events
    existing = payment_webhook_crud.get_by_gateway_event_id(
        db, gateway=webhook_in.gateway, gateway_event_id=webhook_in.gateway_event_id
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Webhook event already processed"
        )

    webhook = payment_webhook_crud.create(db, obj_in=webhook_data)

    # TODO: Trigger async webhook processing
    # from app.tasks.payment_tasks import process_webhook
    # process_webhook.delay(webhook.id)

    return webhook

@router.get("/webhooks", response_model=List[PaymentWebhookResponse])
def list_payment_webhooks(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    processed_only: bool = Query(None, description="Filter by processed status"),
    gateway: Optional[str] = Query(None, description="Filter by gateway")
):
    """
    List payment webhooks.
    """
    # Parse enum values
    gateway_enum = None
    if gateway:
        try:
            gateway_enum = PaymentGateway(gateway)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid gateway: {gateway}"
            )

    if processed_only is True:
        webhooks = db.query(PaymentWebhook).filter(
            and_(
                PaymentWebhook.tenant_id == tenant_id,
                PaymentWebhook.processed == True
            )
        ).offset(skip).limit(limit).all()
    elif processed_only is False:
        webhooks = payment_webhook_crud.get_unprocessed(
            db, gateway=gateway_enum, limit=limit
        )
    else:
        webhooks = db.query(PaymentWebhook).filter(
            PaymentWebhook.tenant_id == tenant_id
        ).offset(skip).limit(limit).all()

    return webhooks

# Refund Endpoints
@router.post("/refunds", response_model=PaymentRefundResponse, status_code=status.HTTP_201_CREATED)
def create_payment_refund(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    refund_in: PaymentRefundCreate
):
    """
    Create a new payment refund.
    """
    # Validate transaction exists and belongs to tenant
    transaction = payment_transaction_crud.get(db, id=refund_in.transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    if transaction.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Check if refund amount exceeds transaction amount
    existing_refunds = payment_refund_crud.get_by_transaction(db, transaction_id=refund_in.transaction_id)
    refunded_amount = sum(r.amount for r in existing_refunds)
    if refund_in.amount + refunded_amount > transaction.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refund amount exceeds transaction amount"
        )

    refund_data = refund_in.dict()
    refund_data["tenant_id"] = tenant_id
    if not refund_data.get("processed_by"):
        refund_data["processed_by"] = current_user.id

    refund = payment_refund_crud.create(db, obj_in=refund_data)

    # TODO: Trigger async refund processing
    # from app.tasks.payment_tasks import process_refund
    # process_refund.delay(refund.id)

    return refund

@router.get("/refunds/{refund_id}", response_model=PaymentRefundResponse)
def get_payment_refund(
    refund_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific payment refund.
    """
    refund = payment_refund_crud.get(db, id=refund_id)
    if not refund:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment refund not found"
        )

    if refund.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return refund

@router.get("/refunds", response_model=List[PaymentRefundResponse])
def list_payment_refunds(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None, description="Filter by status"),
    gateway: Optional[str] = Query(None, description="Filter by gateway"),
    transaction_id: Optional[int] = Query(None, description="Filter by transaction"),
    date_from: Optional[date] = Query(None, description="Filter from date"),
    date_to: Optional[date] = Query(None, description="Filter to date"),
    min_amount: Optional[float] = Query(None, ge=0, description="Minimum amount"),
    max_amount: Optional[float] = Query(None, ge=0, description="Maximum amount"),
    reason: Optional[str] = Query(None, description="Filter by refund reason"),
    processed_by: Optional[int] = Query(None, description="Filter by processor")
):
    """
    List payment refunds.
    """
    # Parse enum values
    status_enum = None
    if status:
        try:
            status_enum = PaymentRefundStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status}"
            )

    gateway_enum = None
    if gateway:
        try:
            gateway_enum = PaymentGateway(gateway)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid gateway: {gateway}"
            )

    refunds, total = payment_refund_crud.get_with_filters(
        db=db,
        tenant_id=tenant_id,
        skip=skip,
        limit=limit,
        status=status_enum,
        gateway=gateway_enum,
        transaction_id=transaction_id,
        date_from=date_from,
        date_to=date_to,
        min_amount=min_amount,
        max_amount=max_amount,
        reason=reason,
        processed_by=processed_by
    )

    return refunds

# Analytics Endpoints
@router.get("/analytics/summary", response_model=PaymentSummary)
def get_payment_summary(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    date_from: Optional[date] = Query(None, description="Start date for analytics"),
    date_to: Optional[date] = Query(None, description="End date for analytics")
):
    """
    Get payment summary statistics.
    """
    transaction_stats = payment_transaction_crud.get_transaction_stats(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to
    )

    refund_stats = payment_refund_crud.get_refund_stats(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to
    )

    method_stats = payment_method_crud.get_payment_methods_stats(db, tenant_id=tenant_id)

    return PaymentSummary(
        total_methods=method_stats["total_methods"],
        active_methods=method_stats["active_methods"],
        expired_methods=method_stats["expired_methods"],
        total_transactions=transaction_stats["total_transactions"],
        total_volume=transaction_stats["total_amount"],
        total_fees=transaction_stats["total_fees"],
        net_volume=transaction_stats["net_amount"],
        total_refunds=refund_stats["total_refunds"],
        refund_amount=refund_stats["total_refund_amount"],
        success_rate=transaction_stats["success_rate"],
        average_transaction_value=transaction_stats["average_transaction_amount"]
    )

@router.get("/analytics/gateways", response_model=List[PaymentGatewayAnalytics])
def get_gateway_analytics(
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user),
    date_from: Optional[date] = Query(None, description="Start date for analytics"),
    date_to: Optional[date] = Query(None, description="End date for analytics")
):
    """
    Get payment gateway analytics.
    """
    transaction_stats = payment_transaction_crud.get_transaction_stats(
        db, tenant_id=tenant_id, date_from=date_from, date_to=date_to
    )

    analytics = []
    for gateway_name, stats in transaction_stats["gateway_breakdown"].items():
        analytics.append(PaymentGatewayAnalytics(
            gateway=gateway_name,
            total_transactions=stats["count"],
            total_amount=stats["amount"],
            total_fees=stats["fees"],
            net_amount=stats["amount"] - stats["fees"],
            successful_transactions=stats["successful"],
            failed_transactions=stats["failed"],
            refunded_transactions=0,  # TODO: Calculate from refunds
            disputed_transactions=0,  # TODO: Calculate from disputes
            success_rate=(stats["successful"] / stats["count"] * 100) if stats["count"] > 0 else 0,
            refund_rate=0,  # TODO: Calculate
            dispute_rate=0,  # TODO: Calculate
            average_transaction_amount=stats["amount"] / stats["count"] if stats["count"] > 0 else 0,
            average_fee=stats["fees"] / stats["count"] if stats["count"] > 0 else 0
        ))

    return analytics

@router.get("/analytics/methods/{user_id}", response_model=List[PaymentMethodAnalytics])
def get_payment_method_analytics(
    user_id: int,
    *,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """
    Get payment method analytics for a user.
    """
    # Users can only access their own analytics or admins can access any
    if user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    payment_methods = payment_method_crud.get_by_user(db, user_id=user_id)
    analytics = []

    for method in payment_methods:
        # Get transactions for this payment method
        transactions, _ = payment_transaction_crud.get_with_filters(
            db, tenant_id=tenant_id, payment_method_id=method.id, limit=10000
        )

        successful = len([t for t in transactions if t.status == PaymentTransactionStatus.COMPLETED])
        failed = len([t for t in transactions if t.status == PaymentTransactionStatus.FAILED])

        total_amount = sum(t.amount for t in transactions if t.status == PaymentTransactionStatus.COMPLETED)

        analytics.append(PaymentMethodAnalytics(
            payment_method_id=method.id,
            method_type=method.method_type,
            gateway=method.gateway,
            total_transactions=len(transactions),
            total_amount=total_amount,
            successful_transactions=successful,
            failed_transactions=failed,
            success_rate=(successful / len(transactions) * 100) if transactions else 0,
            average_transaction_amount=total_amount / successful if successful > 0 else 0,
            last_used=method.last_used
        ))

    return analytics