from typing import List, Optional, Dict, Any
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.crud.base import CRUDBase
from app.models.payment import (
    PaymentMethod, PaymentTransaction, PaymentWebhook, PaymentRefund,
    PaymentMethodType, PaymentMethodStatus, PaymentGateway,
    PaymentTransactionStatus, PaymentRefundStatus
)
from app.schemas.payment import (
    PaymentMethodCreate, PaymentMethodUpdate,
    PaymentTransactionCreate, PaymentTransactionUpdate,
    PaymentWebhookCreate, PaymentWebhookUpdate,
    PaymentRefundCreate, PaymentRefundUpdate
)

class PaymentMethodCRUD(CRUDBase[PaymentMethod, PaymentMethodCreate, PaymentMethodUpdate]):
    def get_by_user(self, db: Session, *, user_id: int, active_only: bool = True) -> List[PaymentMethod]:
        query = db.query(self.model).filter(PaymentMethod.user_id == user_id)
        if active_only:
            query = query.filter(PaymentMethod.status == PaymentMethodStatus.ACTIVE)
        return query.order_by(PaymentMethod.is_default.desc(), PaymentMethod.created_at.desc()).all()

    def get_by_gateway_id(self, db: Session, *, gateway: PaymentGateway, gateway_id: str) -> Optional[PaymentMethod]:
        return (
            db.query(self.model)
            .filter(
                and_(
                    PaymentMethod.gateway == gateway,
                    PaymentMethod.gateway_id == gateway_id
                )
            )
            .first()
        )

    def get_user_default(self, db: Session, *, user_id: int) -> Optional[PaymentMethod]:
        return (
            db.query(self.model)
            .filter(
                and_(
                    PaymentMethod.user_id == user_id,
                    PaymentMethod.is_default == True,
                    PaymentMethod.status == PaymentMethodStatus.ACTIVE
                )
            )
            .first()
        )

    def set_default(self, db: Session, *, payment_method: PaymentMethod) -> PaymentMethod:
        # Remove default from all other payment methods for this user
        db.query(self.model).filter(
            and_(
                PaymentMethod.user_id == payment_method.user_id,
                PaymentMethod.id != payment_method.id
            )
        ).update({"is_default": False})

        # Set this one as default
        payment_method.is_default = True
        db.commit()
        db.refresh(payment_method)
        return payment_method

    def get_expired(self, db: Session, *, tenant_id: int = None) -> List[PaymentMethod]:
        today = datetime.utcnow().date()
        query = db.query(self.model).filter(PaymentMethod.expires_at < today)

        if tenant_id:
            query = query.filter(PaymentMethod.tenant_id == tenant_id)

        return query.all()

    def get_payment_methods_stats(self, db: Session, *, tenant_id: int) -> Dict[str, Any]:
        total_methods = (
            db.query(func.count(self.model.id))
            .filter(PaymentMethod.tenant_id == tenant_id)
            .scalar()
        )

        active_methods = (
            db.query(func.count(self.model.id))
            .filter(
                and_(
                    PaymentMethod.tenant_id == tenant_id,
                    PaymentMethod.status == PaymentMethodStatus.ACTIVE
                )
            )
            .scalar()
        )

        expired_methods = (
            db.query(func.count(self.model.id))
            .filter(
                and_(
                    PaymentMethod.tenant_id == tenant_id,
                    PaymentMethod.status == PaymentMethodStatus.EXPIRED
                )
            )
            .scalar()
        )

        # Gateway breakdown
        gateway_breakdown = (
            db.query(
                PaymentMethod.gateway,
                func.count(PaymentMethod.id).label("count")
            )
            .filter(PaymentMethod.tenant_id == tenant_id)
            .group_by(PaymentMethod.gateway)
            .all()
        )

        return {
            "total_methods": total_methods,
            "active_methods": active_methods,
            "expired_methods": expired_methods,
            "gateway_breakdown": {g.gateway.value: g.count for g in gateway_breakdown}
        }

class PaymentTransactionCRUD(CRUDBase[PaymentTransaction, PaymentTransactionCreate, PaymentTransactionUpdate]):
    def get_by_gateway_id(self, db: Session, *, gateway: PaymentGateway, gateway_transaction_id: str) -> Optional[PaymentTransaction]:
        return (
            db.query(self.model)
            .filter(
                and_(
                    PaymentTransaction.gateway == gateway,
                    PaymentTransaction.gateway_transaction_id == gateway_transaction_id
                )
            )
            .first()
        )

    def get_by_user(self, db: Session, *, user_id: int, skip: int = 0, limit: int = 100) -> List[PaymentTransaction]:
        return (
            db.query(self.model)
            .filter(PaymentTransaction.user_id == user_id)
            .order_by(PaymentTransaction.created_at.desc())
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
        status: Optional[PaymentTransactionStatus] = None,
        gateway: Optional[PaymentGateway] = None,
        user_id: Optional[int] = None,
        payment_method_id: Optional[int] = None,
        donation_id: Optional[int] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        currency: Optional[str] = None,
        risk_score_min: Optional[int] = None,
        risk_score_max: Optional[int] = None
    ) -> tuple[List[PaymentTransaction], int]:
        query = db.query(self.model).filter(PaymentTransaction.tenant_id == tenant_id)

        if status:
            query = query.filter(PaymentTransaction.status == status)
        if gateway:
            query = query.filter(PaymentTransaction.gateway == gateway)
        if user_id:
            query = query.filter(PaymentTransaction.user_id == user_id)
        if payment_method_id:
            query = query.filter(PaymentTransaction.payment_method_id == payment_method_id)
        if donation_id:
            query = query.filter(PaymentTransaction.donation_id == donation_id)
        if date_from:
            query = query.filter(PaymentTransaction.created_at >= date_from)
        if date_to:
            query = query.filter(PaymentTransaction.created_at <= date_to)
        if min_amount is not None:
            query = query.filter(PaymentTransaction.amount >= min_amount)
        if max_amount is not None:
            query = query.filter(PaymentTransaction.amount <= max_amount)
        if currency:
            query = query.filter(PaymentTransaction.currency == currency)
        if risk_score_min is not None:
            query = query.filter(PaymentTransaction.risk_score >= risk_score_min)
        if risk_score_max is not None:
            query = query.filter(PaymentTransaction.risk_score <= risk_score_max)

        total = query.count()
        transactions = query.order_by(PaymentTransaction.created_at.desc()).offset(skip).limit(limit).all()
        return transactions, total

    def get_transaction_stats(self, db: Session, *, tenant_id: int, date_from: date = None, date_to: date = None) -> Dict[str, Any]:
        query = db.query(self.model).filter(PaymentTransaction.tenant_id == tenant_id)

        if date_from:
            query = query.filter(PaymentTransaction.created_at >= date_from)
        if date_to:
            query = query.filter(PaymentTransaction.created_at <= date_to)

        transactions = query.all()

        total_amount = sum(t.amount for t in transactions)
        total_fees = sum(t.gateway_fee or 0 for t in transactions)
        successful = len([t for t in transactions if t.status == PaymentTransactionStatus.COMPLETED])
        failed = len([t for t in transactions if t.status == PaymentTransactionStatus.FAILED])
        refunded = len([t for t in transactions if t.status == PaymentTransactionStatus.REFUNDED])

        # Gateway breakdown
        gateway_stats = {}
        for transaction in transactions:
            gateway = transaction.gateway.value
            if gateway not in gateway_stats:
                gateway_stats[gateway] = {
                    "count": 0,
                    "amount": 0,
                    "fees": 0,
                    "successful": 0,
                    "failed": 0
                }

            gateway_stats[gateway]["count"] += 1
            gateway_stats[gateway]["amount"] += transaction.amount
            gateway_stats[gateway]["fees"] += transaction.gateway_fee or 0

            if transaction.status == PaymentTransactionStatus.COMPLETED:
                gateway_stats[gateway]["successful"] += 1
            elif transaction.status == PaymentTransactionStatus.FAILED:
                gateway_stats[gateway]["failed"] += 1

        return {
            "total_transactions": len(transactions),
            "total_amount": total_amount,
            "total_fees": total_fees,
            "net_amount": total_amount - total_fees,
            "successful_transactions": successful,
            "failed_transactions": failed,
            "refunded_transactions": refunded,
            "success_rate": (successful / len(transactions) * 100) if transactions else 0,
            "average_transaction_amount": total_amount / len(transactions) if transactions else 0,
            "average_fee": total_fees / len(transactions) if transactions else 0,
            "gateway_breakdown": gateway_stats
        }

class PaymentWebhookCRUD(CRUDBase[PaymentWebhook, PaymentWebhookCreate, PaymentWebhookUpdate]):
    def get_by_gateway_event_id(self, db: Session, *, gateway: PaymentGateway, gateway_event_id: str) -> Optional[PaymentWebhook]:
        return (
            db.query(self.model)
            .filter(
                and_(
                    PaymentWebhook.gateway == gateway,
                    PaymentWebhook.gateway_event_id == gateway_event_id
                )
            )
            .first()
        )

    def get_unprocessed(self, db: Session, *, gateway: PaymentGateway = None, limit: int = 100) -> List[PaymentWebhook]:
        query = db.query(self.model).filter(PaymentWebhook.processed == False)

        if gateway:
            query = query.filter(PaymentWebhook.gateway == gateway)

        return query.order_by(PaymentWebhook.created_at.asc()).limit(limit).all()

    def mark_processed(self, db: Session, *, webhook: PaymentWebhook, error_message: str = None) -> PaymentWebhook:
        webhook.processed = True
        webhook.processed_at = datetime.utcnow()
        if error_message:
            webhook.processing_error = error_message
        else:
            webhook.processing_error = None

        db.commit()
        db.refresh(webhook)
        return webhook

    def increment_retry_count(self, db: Session, *, webhook: PaymentWebhook) -> PaymentWebhook:
        webhook.retry_count += 1
        db.commit()
        db.refresh(webhook)
        return webhook

class PaymentRefundCRUD(CRUDBase[PaymentRefund, PaymentRefundCreate, PaymentRefundUpdate]):
    def get_by_gateway_id(self, db: Session, *, gateway: PaymentGateway, gateway_refund_id: str) -> Optional[PaymentRefund]:
        return (
            db.query(self.model)
            .filter(
                and_(
                    PaymentRefund.gateway == gateway,
                    PaymentRefund.gateway_refund_id == gateway_refund_id
                )
            )
            .first()
        )

    def get_by_transaction(self, db: Session, *, transaction_id: int) -> List[PaymentRefund]:
        return (
            db.query(self.model)
            .filter(PaymentRefund.transaction_id == transaction_id)
            .order_by(PaymentRefund.created_at.desc())
            .all()
        )

    def get_with_filters(
        self,
        db: Session,
        *,
        tenant_id: int,
        skip: int = 0,
        limit: int = 100,
        status: Optional[PaymentRefundStatus] = None,
        gateway: Optional[PaymentGateway] = None,
        transaction_id: Optional[int] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        reason: Optional[str] = None,
        processed_by: Optional[int] = None
    ) -> tuple[List[PaymentRefund], int]:
        query = db.query(self.model).filter(PaymentRefund.tenant_id == tenant_id)

        if status:
            query = query.filter(PaymentRefund.status == status)
        if gateway:
            query = query.filter(PaymentRefund.gateway == gateway)
        if transaction_id:
            query = query.filter(PaymentRefund.transaction_id == transaction_id)
        if date_from:
            query = query.filter(PaymentRefund.created_at >= date_from)
        if date_to:
            query = query.filter(PaymentRefund.created_at <= date_to)
        if min_amount is not None:
            query = query.filter(PaymentRefund.amount >= min_amount)
        if max_amount is not None:
            query = query.filter(PaymentRefund.amount <= max_amount)
        if reason:
            query = query.filter(PaymentRefund.reason == reason)
        if processed_by:
            query = query.filter(PaymentRefund.processed_by == processed_by)

        total = query.count()
        refunds = query.order_by(PaymentRefund.created_at.desc()).offset(skip).limit(limit).all()
        return refunds, total

    def get_refund_stats(self, db: Session, *, tenant_id: int, date_from: date = None, date_to: date = None) -> Dict[str, Any]:
        query = db.query(self.model).filter(PaymentRefund.tenant_id == tenant_id)

        if date_from:
            query = query.filter(PaymentRefund.created_at >= date_from)
        if date_to:
            query = query.filter(PaymentRefund.created_at <= date_to)

        refunds = query.all()

        total_amount = sum(r.amount for r in refunds)
        total_fees = sum(r.gateway_fee or 0 for r in refunds)
        completed = len([r for r in refunds if r.status == PaymentRefundStatus.COMPLETED])
        pending = len([r for r in refunds if r.status == PaymentRefundStatus.PENDING])
        failed = len([r for r in refunds if r.status == PaymentRefundStatus.FAILED])

        return {
            "total_refunds": len(refunds),
            "total_refund_amount": total_amount,
            "total_refund_fees": total_fees,
            "net_refund_amount": total_amount - total_fees,
            "completed_refunds": completed,
            "pending_refunds": pending,
            "failed_refunds": failed,
            "average_refund_amount": total_amount / len(refunds) if refunds else 0
        }

payment_method_crud = PaymentMethodCRUD(PaymentMethod)
payment_transaction_crud = PaymentTransactionCRUD(PaymentTransaction)
payment_webhook_crud = PaymentWebhookCRUD(PaymentWebhook)
payment_refund_crud = PaymentRefundCRUD(PaymentRefund)