from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from app.database.engine import AsyncSessionLocal
from app.database.repositories.user_repo import UserRepository

class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        user = data.get("event_from_user")
        if user is None:
            return await handler(event, data)

        async with AsyncSessionLocal() as session:
            user_repo = UserRepository(session)
            db_user = await user_repo.get_user_by_telegram_id(user.id)
            
            if not db_user:
                db_user = await user_repo.create_user(
                    telegram_id=user.id,
                    full_name=user.full_name,
                    username=user.username
                )
            
            data["db_user"] = db_user
            
        return await handler(event, data)
