from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# Create Celery app
celery_app = Celery(
    "ministrymate",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.donations", "app.tasks.reports"]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "process-recurring-donations": {
            "task": "app.tasks.donations.process_recurring_donations",
            "schedule": crontab(minute=0, hour=0),  # Daily at midnight
        },
        "send-donation-reminders": {
            "task": "app.tasks.donations.send_donation_reminders",
            "schedule": crontab(minute=0, hour=9),  # Daily at 9 AM
        },
        "generate-daily-reports": {
            "task": "app.tasks.reports.generate_daily_reports",
            "schedule": crontab(minute=30, hour=23),  # Daily at 11:30 PM
        },
        "generate-weekly-reports": {
            "task": "app.tasks.reports.generate_weekly_reports",
            "schedule": crontab(minute=0, hour=8, day_of_week=1),  # Monday at 8 AM
        },
        "generate-monthly-reports": {
            "task": "app.tasks.reports.generate_monthly_reports",
            "schedule": crontab(minute=0, hour=8, day_of_month=1),  # First of month at 8 AM
        },
        "cleanup-old-webhooks": {
            "task": "app.tasks.donations.cleanup_old_webhooks",
            "schedule": crontab(minute=0, hour=2, day_of_week=0),  # Sunday at 2 AM
        },
        "retry-failed-payments": {
            "task": "app.tasks.donations.retry_failed_payments",
            "schedule": crontab(minute=30, hour=1),  # Daily at 1:30 AM
        },
    },
    task_routes={
        "app.tasks.donations.process_recurring_donations": {"queue": "donations"},
        "app.tasks.donations.send_donation_reminders": {"queue": "notifications"},
        "app.tasks.reports.generate_daily_reports": {"queue": "reports"},
        "app.tasks.reports.generate_weekly_reports": {"queue": "reports"},
        "app.tasks.reports.generate_monthly_reports": {"queue": "reports"},
        "app.tasks.donations.cleanup_old_webhooks": {"queue": "maintenance"},
        "app.tasks.donations.retry_failed_payments": {"queue": "payments"},
    },
)

if __name__ == "__main__":
    celery_app.start()