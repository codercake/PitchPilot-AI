"""
PitchPilot AI — Redis Caching Utility
"""

import json
import functools
from typing import Any, Optional
import redis.asyncio as redis
from app.core.config import get_settings

settings = get_settings()

class CacheService:
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

    async def get(self, key: str) -> Optional[Any]:
        data = await self.redis_client.get(key)
        return json.loads(data) if data else None

    async def set(self, key: str, value: Any, expire: int = 300):
        """Set a value in cache with a default expiration of 5 minutes."""
        await self.redis_client.set(key, json.dumps(value), ex=expire)

    async def delete(self, key: str):
        await self.redis_client.delete(key)

cache_service = CacheService()

def cache_response(key_prefix: str, expire: int = 300):
    """
    Decorator to cache FastAPI endpoint responses in Redis.
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # Try to build a unique key based on current user if present in kwargs
            user = kwargs.get("current_user")
            user_id = str(user.id) if user else "anonymous"
            cache_key = f"{key_prefix}:{user_id}"
            
            # Check cache
            cached_data = await cache_service.get(cache_key)
            if cached_data:
                return cached_data
            
            # Execute original function
            response = await func(*args, **kwargs)
            
            # Store in cache
            await cache_service.set(cache_key, response, expire=expire)
            return response
        return wrapper
    return decorator
