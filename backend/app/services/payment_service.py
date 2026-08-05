"""
PitchPilot AI — Razorpay Payment Service

Handles creation of payment links and subscription management via Razorpay API.
"""

import razorpay
from typing import Dict, Any, Optional
from app.core.config import get_settings

settings = get_settings()

class RazorpayService:
    def __init__(self):
        self.client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )

    def create_payment_link(
        self, 
        invoice_id: str, 
        amount: float, 
        currency: str, 
        customer_name: str, 
        customer_email: str
    ) -> Dict[str, Any]:
        """
        Create a one-time payment link for an invoice.
        """
        data = {
            "amount": int(amount * 100), # Razorpay expects paise
            "currency": currency,
            "accept_partial": False,
            "description": f"Payment for Invoice {invoice_id}",
            "customer": {
                "name": customer_name,
                "email": customer_email,
            },
            "notify": {
                "sms": True,
                "email": True
            },
            "reminder_enable": True,
            "notes": {
                "invoice_id": invoice_id
            },
            "callback_url": f"{settings.FRONTEND_APP_URL}/dashboard/invoices/{invoice_id}/success",
            "callback_method": "get"
        }
        
        return self.client.payment_link.create(data)

    def create_subscription(
        self, 
        plan_id: str, 
        customer_email: str,
        total_count: int = 12
    ) -> Dict[str, Any]:
        """
        Create a recurring subscription.
        """
        data = {
            "plan_id": plan_id,
            "total_count": total_count,
            "quantity": 1,
            "customer_notify": 1,
            "notes": {
                "customer_email": customer_email
            }
        }

        return self.client.subscription.create(data)

    def cancel_subscription(self, subscription_id: str, at_cycle_end: bool = True) -> Dict[str, Any]:
        """Cancel a recurring subscription (defaults to end of current cycle)."""
        return self.client.subscription.cancel(
            subscription_id,
            at_cycle_end=at_cycle_end,
        )

    def pause_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Pause a recurring subscription immediately."""
        return self.client.subscription.pause(subscription_id, at="now")

    def resume_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Resume a paused subscription."""
        return self.client.subscription.resume(subscription_id)

    def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """
        Verify the signature of a webhook event.
        """
        return self.client.utility.verify_webhook_signature(
            payload.decode("utf-8"), 
            signature, 
            settings.RAZORPAY_WEBHOOK_SECRET
        )

payment_service = RazorpayService()
