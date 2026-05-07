from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message
from app.config import settings

class LimitMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        
        # Only apply to photo or document uploads
        if not (event.photo or event.document):
            return await handler(event, data)
            
        db_user = data.get("db_user")
        if not db_user:
            return await handler(event, data)

        if not db_user.is_premium:
            if db_user.daily_count >= settings.daily_free_limit:
                await event.answer(
                    f"⚠️ Siz kunlik konversiya limitiga ({settings.daily_free_limit} ta) yetib keldingiz.\n\n"
                    "Cheksiz konversiya uchun /premium xarid qiling!"
                )
                return
                
        return await handler(event, data)
