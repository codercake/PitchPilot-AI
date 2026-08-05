"""
PitchPilot AI — Shared slowapi Limiter

Single limiter instance reused by both the app entrypoint and every
rate-limited endpoint (slowapi requires the same instance for the
RateLimitExceeded handler to work).
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
