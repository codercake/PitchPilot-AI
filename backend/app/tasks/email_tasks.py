"""
PitchPilot AI — Email Automation Celery Tasks

Automation engine for outbound email: per-message sending plus the two
scheduled sweeps (overdue payment reminders and follow-ups) driven by
Celery beat.
"""

import uuid
from datetime import datetime, timedelta, timezone

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models.campaign import EmailMessage, EmailSendStatus
from app.models.invoice import Invoice, InvoiceStatus
from app.services.email_service import email_service
from app.tasks.celery_app import celery_app

settings = get_settings()

# ---------------------------------------------------------------------------
# Per-message send
# ---------------------------------------------------------------------------


@celery_app.task(name="app.tasks.email_tasks.send_email")
def send_email(message_id: str):
    """Deliver a single queued EmailMessage over SMTP and record its status."""
    db = SessionLocal()
    try:
        message = db.query(EmailMessage).filter(EmailMessage.id == uuid.UUID(message_id)).first()
        if not message:
            print(f"[email] message {message_id} not found.")
            return

        result = email_service.send(
            to_email=message.to_email,
            subject=message.subject,
            body=message.body,
        )

        if result.success:
            message.status = EmailSendStatus.SENT
            message.sent_at = datetime.now(timezone.utc)
            message.error_message = None
            print(f"[email] sent to {message.to_email} ({message.email_type})")
        else:
            message.status = EmailSendStatus.FAILED
            message.error_message = result.error_message
            print(f"[email] FAILED to {message.to_email}: {result.error_message}")

        db.commit()
    except Exception as e:  # noqa: BLE001
        db.rollback()
        print(f"[email] error processing message {message_id}: {e}")
    finally:
        db.close()


def _enqueue_message(db, *, to_email: str, subject: str, body: str,
                     email_type: str, invoice_id=None, campaign_id=None,
                     org_id=None, user_id=None):
    """Create an EmailMessage row and enqueue its send."""
    message = EmailMessage(
        to_email=to_email,
        subject=subject,
        body=body,
        email_type=email_type,
        invoice_id=invoice_id,
        campaign_id=campaign_id,
        org_id=org_id,
        user_id=user_id,
        status=EmailSendStatus.PENDING,
    )
    db.add(message)
    db.flush()
    db.commit()
    db.refresh(message)
    send_email.delay(str(message.id))
    return message


# ---------------------------------------------------------------------------
# Scheduled sweep 1 — overdue invoices → payment reminder
# ---------------------------------------------------------------------------


@celery_app.task(name="app.tasks.email_tasks.mark_invoices_overdue_and_remind")
def mark_invoices_overdue_and_remind():
    """
    Daily: flip SENT invoices past their due date to OVERDUE and email the
    client a payment reminder (once — skips invoices that already have one).
    """
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        overdue = (
            db.query(Invoice)
            .filter(
                Invoice.status == InvoiceStatus.SENT,
                Invoice.due_date.isnot(None),
                Invoice.due_date < now,
                Invoice.client_email.isnot(None),
            )
            .all()
        )

        marked = 0
        reminded = 0
        for invoice in overdue:
            invoice.status = InvoiceStatus.OVERDUE
            marked += 1

            existing = (
                db.query(EmailMessage)
                .filter(
                    EmailMessage.invoice_id == invoice.id,
                    EmailMessage.email_type == "payment_reminder",
                    EmailMessage.status.in_([EmailSendStatus.PENDING, EmailSendStatus.SENT]),
                )
                .first()
            )
            if existing:
                continue

            body = (
                f"Dear {invoice.client_name},\n\n"
                f"This is a friendly reminder that invoice {invoice.invoice_number} "
                f"for {invoice.currency} {invoice.total_amount:.2f} was due on "
                f"{invoice.due_date.strftime('%d %b %Y')} and is now overdue.\n"
            )
            if invoice.razorpay_payment_link_url:
                body += f"\nYou can settle it here: {invoice.razorpay_payment_link_url}\n"
            body += (
                "\nIf payment has already been made, please ignore this message.\n\n"
                "Best regards,\nPitchPilot AI"
            )

            _enqueue_message(
                db,
                to_email=invoice.client_email,
                subject=f"Payment Reminder: {invoice.invoice_number}",
                body=body,
                email_type="payment_reminder",
                invoice_id=invoice.id,
                user_id=invoice.user_id,
                org_id=invoice.org_id,
            )
            reminded += 1

        db.commit()
        print(f"[email] overdue sweep: {marked} invoices marked OVERDUE, {reminded} reminders queued.")
    except Exception as e:  # noqa: BLE001
        db.rollback()
        print(f"[email] overdue sweep error: {e}")
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Scheduled sweep 2 — follow-ups on unpaid / recently paid invoices
# ---------------------------------------------------------------------------


@celery_app.task(name="app.tasks.email_tasks.process_follow_ups")
def process_follow_ups():
    """
    Daily: for SENT (unpaid) or PAID invoices, queue a follow-up email when
    the last follow-up is older than FOLLOWUP_DAYS_DEFAULT and the number of
    follow-ups sent is below max_follow_ups (default 3).
    """
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        follow_up_days = settings.FOLLOWUP_DAYS_DEFAULT
        max_follow_ups = 3

        candidates = (
            db.query(Invoice)
            .filter(
                Invoice.status.in_([InvoiceStatus.SENT, InvoiceStatus.PAID]),
                Invoice.client_email.isnot(None),
            )
            .all()
        )

        queued = 0
        for invoice in candidates:
            sent_follow_ups = (
                db.query(EmailMessage)
                .filter(
                    EmailMessage.invoice_id == invoice.id,
                    EmailMessage.email_type == "follow_up",
                )
                .order_by(EmailMessage.created_at.desc())
                .all()
            )

            if len(sent_follow_ups) >= max_follow_ups:
                continue

            last_sent = sent_follow_ups[0].created_at if sent_follow_ups else None
            if last_sent is not None and (now - last_sent) < timedelta(days=follow_up_days):
                continue

            follow_up_number = len(sent_follow_ups) + 1
            body = (
                f"Dear {invoice.client_name},\n\n"
                f"Just following up on invoice {invoice.invoice_number} "
                f"({invoice.currency} {invoice.total_amount:.2f}). "
                f"This is follow-up #{follow_up_number}."
            )
            if invoice.razorpay_payment_link_url:
                body += f"\n\nYou can pay here: {invoice.razorpay_payment_link_url}\n"
            body += (
                "\n\nHappy to answer any questions.\n\n"
                "Best regards,\nPitchPilot AI"
            )

            _enqueue_message(
                db,
                to_email=invoice.client_email,
                subject=f"Following up: {invoice.invoice_number}",
                body=body,
                email_type="follow_up",
                invoice_id=invoice.id,
                user_id=invoice.user_id,
                org_id=invoice.org_id,
            )
            queued += 1

        db.commit()
        print(f"[email] follow-up sweep: {queued} follow-ups queued.")
    except Exception as e:  # noqa: BLE001
        db.rollback()
        print(f"[email] follow-up sweep error: {e}")
    finally:
        db.close()
