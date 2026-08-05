"""
PitchPilot AI — Celery Application Configuration

Initializes Celery with Redis as broker and backend.
"""

import os
from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "pitchpilot",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

# Include tasks explicitly
celery_app.conf.update(
    imports=[
        "app.tasks.invoice_tasks",
        "app.tasks.email_tasks",
        "app.tasks.subscription_tasks",
    ]
)

# ---- Celery Beat schedule (scheduled automation) ----
celery_app.conf.beat_schedule = {
    "reconcile-subscriptions-daily": {
        "task": "app.tasks.subscription_tasks.reconcile_subscriptions",
        "schedule": crontab(hour=3, minute=0),
    },
    "mark-invoices-overdue-daily": {
        "task": "app.tasks.email_tasks.mark_invoices_overdue_and_remind",
        "schedule": crontab(hour=8, minute=0),
    },
    "process-follow-ups-daily": {
        "task": "app.tasks.email_tasks.process_follow_ups",
        "schedule": crontab(hour=9, minute=30),
    },
}
