from typing import List, Dict, Any, Optional
from datetime import datetime, date, timedelta
from decimal import Decimal
import logging

from celery import current_task
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.tasks.celery import celery_app
from app.database import get_db
from app.models.donation import Donation, DonationStatus, DonationType, RecurringDonation
from app.models.payment import PaymentTransaction, PaymentTransactionStatus, PaymentMethod
from app.models.donor import DonorProfile
from app.core.payments import PaymentGatewayManager
from app.core.receipts import email_receipt_sender
from app.core.config import settings

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def process_recurring_donations(self) -> Dict[str, Any]:
    """
    Process all recurring donations that are due.
    This task runs daily to check for recurring donations that need to be processed.
    """
    logger.info("Starting recurring donation processing")

    try:
        db = next(get_db())
        payment_manager = PaymentGatewayManager()

        # Get current date
        today = date.today()

        # Find recurring donations that are due today
        recurring_donations = db.query(RecurringDonation).filter(
            and_(
                RecurringDonation.is_active == True,
                RecurringDonation.next_donation_date <= today,
                or_(
                    RecurringDonation.end_date.is_(None),
                    RecurringDonation.end_date >= today
                )
            )
        ).all()

        logger.info(f"Found {len(recurring_donations)} recurring donations to process")

        processed_count = 0
        failed_count = 0
        skipped_count = 0

        for recurring_donation in recurring_donations:
            try:
                # Check if we should process this donation
                if not should_process_recurring_donation(recurring_donation, db):
                    skipped_count += 1
                    continue

                # Process the donation
                success = process_single_recurring_donation(recurring_donation, db, payment_manager)

                if success:
                    processed_count += 1
                    logger.info(f"Successfully processed recurring donation {recurring_donation.id}")
                else:
                    failed_count += 1
                    logger.error(f"Failed to process recurring donation {recurring_donation.id}")

            except Exception as e:
                failed_count += 1
                logger.error(f"Error processing recurring donation {recurring_donation.id}: {str(e)}")

                # Update retry count
                recurring_donation.retry_count += 1
                if recurring_donation.retry_count >= recurring_donation.max_retries:
                    recurring_donation.is_active = False
                    logger.warning(f"Recurring donation {recurring_donation.id} deactivated due to max retries")

                db.commit()

        # Update task progress
        current_task.update_state(
            state='PROGRESS',
            meta={'processed': processed_count, 'failed': failed_count, 'skipped': skipped_count}
        )

        logger.info(f"Recurring donation processing completed: {processed_count} processed, {failed_count} failed, {skipped_count} skipped")

        return {
            'status': 'completed',
            'processed': processed_count,
            'failed': failed_count,
            'skipped': skipped_count,
            'total': len(recurring_donations)
        }

    except Exception as e:
        logger.error(f"Error in recurring donation processing: {str(e)}")
        raise self.retry(exc=e, countdown=300)  # Retry in 5 minutes


def should_process_recurring_donation(recurring_donation: RecurringDonation, db: Session) -> bool:
    """Check if a recurring donation should be processed today"""

    # Check if donation is already processed today
    today = date.today()
    existing_donation = db.query(Donation).filter(
        and_(
            Donation.recurring_donation_id == recurring_donation.id,
            Donation.created_at >= today,
            Donation.status != DonationStatus.FAILED
        )
    ).first()

    if existing_donation:
        return False

    # Check if payment method is still valid
    payment_method = db.query(PaymentMethod).filter(
        PaymentMethod.id == recurring_donation.payment_method_id
    ).first()

    if not payment_method or payment_method.status != 'active':
        return False

    return True


def process_single_recurring_donation(
    recurring_donation: RecurringDonation,
    db: Session,
    payment_manager: PaymentGatewayManager
) -> bool:
    """Process a single recurring donation"""

    try:
        # Get payment method
        payment_method = db.query(PaymentMethod).filter(
            PaymentMethod.id == recurring_donation.payment_method_id
        ).first()

        if not payment_method:
            logger.error(f"Payment method not found for recurring donation {recurring_donation.id}")
            return False

        # Create the donation charge
        result = payment_manager.create_charge(
            gateway=recurring_donation.payment_gateway,
            amount=recurring_donation.amount,
            currency=recurring_donation.currency,
            payment_method_id=payment_method.gateway_id,
            description=f"Recurring donation - {recurring_donation.id}",
            metadata={
                'recurring_donation_id': recurring_donation.id,
                'donor_id': recurring_donation.donor_id,
                'type': 'recurring'
            }
        )

        if result['success']:
            # Create donation record
            donation = Donation(
                donor_id=recurring_donation.donor_id,
                amount=recurring_donation.amount,
                currency=recurring_donation.currency,
                donation_type=DonationType.RECURRING,
                status=DonationStatus.COMPLETED,
                payment_method_id=recurring_donation.payment_method_id,
                payment_gateway=recurring_donation.payment_gateway,
                payment_gateway_id=result['transaction_id'],
                category_id=recurring_donation.category_id,
                campaign_id=recurring_donation.campaign_id,
                is_tax_deductible=True,
                recurring_donation_id=recurring_donation.id,
                tenant_id=recurring_donation.tenant_id
            )

            db.add(donation)

            # Update recurring donation
            recurring_donation.last_donation_date = date.today()
            recurring_donation.next_donation_date = calculate_next_donation_date(recurring_donation)
            recurring_donation.retry_count = 0

            db.commit()

            # Send receipt
            try:
                donor_profile = db.query(DonorProfile).filter(
                    DonorProfile.user_id == recurring_donation.donor_id
                ).first()

                if donor_profile:
                    email_receipt_sender.send_donation_receipt(donation, donor_profile.user)

            except Exception as e:
                logger.error(f"Failed to send receipt for donation {donation.id}: {str(e)}")

            return True

        else:
            # Handle failed payment
            recurring_donation.retry_count += 1
            if recurring_donation.retry_count >= recurring_donation.max_retries:
                recurring_donation.is_active = False

            db.commit()
            logger.error(f"Payment failed for recurring donation {recurring_donation.id}: {result.get('error', 'Unknown error')}")
            return False

    except Exception as e:
        logger.error(f"Error processing recurring donation {recurring_donation.id}: {str(e)}")
        return False


def calculate_next_donation_date(recurring_donation: RecurringDonation) -> date:
    """Calculate the next donation date based on frequency"""

    from datetime import timedelta
    from dateutil.relativedelta import relativedelta

    if recurring_donation.frequency == 'daily':
        return date.today() + timedelta(days=1)
    elif recurring_donation.frequency == 'weekly':
        return date.today() + timedelta(weeks=1)
    elif recurring_donation.frequency == 'bi-weekly':
        return date.today() + timedelta(weeks=2)
    elif recurring_donation.frequency == 'monthly':
        return date.today() + relativedelta(months=1)
    elif recurring_donation.frequency == 'quarterly':
        return date.today() + relativedelta(months=3)
    elif recurring_donation.frequency == 'yearly':
        return date.today() + relativedelta(years=1)
    else:
        # Default to monthly
        return date.today() + relativedelta(months=1)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def send_donation_reminders(self) -> Dict[str, Any]:
    """
    Send donation reminders to donors who haven't donated recently.
    """
    logger.info("Starting donation reminder sending")

    try:
        db = next(get_db())

        # Get donors who haven't donated in the last 30 days
        thirty_days_ago = date.today() - timedelta(days=30)

        # Find donors with recent donation history but no recent donations
        donors_to_remind = db.query(DonorProfile).join(
            Donation, Donation.donor_id == DonorProfile.user_id
        ).filter(
            Donation.created_at < thirty_days_ago
        ).group_by(DonorProfile.user_id).all()

        logger.info(f"Found {len(donors_to_remind)} donors to send reminders")

        sent_count = 0
        failed_count = 0

        for donor in donors_to_remind:
            try:
                # Check if donor wants to receive reminders
                if not donor.send_reminders:
                    continue

                # Send reminder (implementation depends on email service)
                success = send_donation_reminder_email(donor)

                if success:
                    sent_count += 1
                else:
                    failed_count += 1

            except Exception as e:
                failed_count += 1
                logger.error(f"Error sending reminder to donor {donor.user_id}: {str(e)}")

        logger.info(f"Donation reminder sending completed: {sent_count} sent, {failed_count} failed")

        return {
            'status': 'completed',
            'sent': sent_count,
            'failed': failed_count,
            'total': len(donors_to_remind)
        }

    except Exception as e:
        logger.error(f"Error in donation reminder sending: {str(e)}")
        raise self.retry(exc=e, countdown=300)


def send_donation_reminder_email(donor: DonorProfile) -> bool:
    """Send a donation reminder email to a donor"""
    # This is a placeholder for actual email sending logic
    # Implementation would depend on email service provider

    try:
        # Get donor's last donation
        db = next(get_db())
        last_donation = db.query(Donation).filter(
            Donation.donor_id == donor.user_id
        ).order_by(Donation.created_at.desc()).first()

        if not last_donation:
            return False

        # Prepare email content
        days_since_donation = (date.today() - last_donation.created_at.date()).days

        # Send email (implementation would go here)
        logger.info(f"Sending reminder to donor {donor.user_id} - {days_since_donation} days since last donation")

        return True

    except Exception as e:
        logger.error(f"Error sending reminder email: {str(e)}")
        return False


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def cleanup_old_webhooks(self) -> Dict[str, Any]:
    """
    Clean up old webhook entries that are no longer needed.
    """
    logger.info("Starting webhook cleanup")

    try:
        db = next(get_db())

        # Delete webhooks older than 30 days that have been processed
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)

        from app.models.payment import PaymentWebhook

        deleted_count = db.query(PaymentWebhook).filter(
            and_(
                PaymentWebhook.processed == True,
                PaymentWebhook.created_at < thirty_days_ago
            )
        ).delete()

        db.commit()

        logger.info(f"Webhook cleanup completed: {deleted_count} webhooks deleted")

        return {
            'status': 'completed',
            'deleted': deleted_count
        }

    except Exception as e:
        logger.error(f"Error in webhook cleanup: {str(e)}")
        raise self.retry(exc=e, countdown=300)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=300)
def retry_failed_payments(self) -> Dict[str, Any]:
    """
    Retry failed payments that are eligible for retry.
    """
    logger.info("Starting failed payment retry")

    try:
        db = next(get_db())

        # Get failed payments with retry count less than max
        from app.models.payment import PaymentTransaction

        failed_payments = db.query(PaymentTransaction).filter(
            and_(
                PaymentTransaction.status == PaymentTransactionStatus.FAILED,
                PaymentTransaction.retry_count < 3
            )
        ).all()

        logger.info(f"Found {len(failed_payments)} failed payments to retry")

        retried_count = 0
        success_count = 0
        still_failed_count = 0

        for payment in failed_payments:
            try:
                # Retry logic would go here
                # This would depend on the specific payment gateway

                payment.retry_count += 1
                db.commit()
                retried_count += 1

                # Simulate retry result
                success = True  # This would be actual retry logic

                if success:
                    success_count += 1
                else:
                    still_failed_count += 1

            except Exception as e:
                logger.error(f"Error retrying payment {payment.id}: {str(e)}")
                still_failed_count += 1

        logger.info(f"Failed payment retry completed: {retried_count} retried, {success_count} successful, {still_failed_count} still failed")

        return {
            'status': 'completed',
            'retried': retried_count,
            'successful': success_count,
            'still_failed': still_failed_count
        }

    except Exception as e:
        logger.error(f"Error in failed payment retry: {str(e)}")
        raise self.retry(exc=e, countdown=300)