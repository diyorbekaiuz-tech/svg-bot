import time
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message
import redis.asyncio as redis

from app.config import settings

class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate_limit: int = 1):
        self.rate_limit = rate_limit
        self.redis = redis.from_url(settings.redis_url, decode_responses=True)

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        
        # Rate limit key
        key = f"throttle_{user_id}"
        
        is_allowed = await self.redis.setnx(key, "1")
        if not is_allowed:
            return # Ignore message
            
        await self.redis.expire(key, self.rate_limit)
        
        return await handler(event, data)
