from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from datetime import datetime, date
from app.database.models import User

class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_by_telegram_id(self, telegram_id: int) -> User | None:
        result = await self.session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalars().first()

    async def create_user(self, telegram_id: int, full_name: str, username: str | None = None) -> User:
        user = User(
            telegram_id=telegram_id,
            full_name=full_name,
            username=username,
            daily_reset=date.today()
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def increment_daily_count(self, user_id: int) -> None:
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(daily_count=User.daily_count + 1)
        )
        await self.session.commit()

    async def reset_daily_limits(self) -> None:
        today = date.today()
        await self.session.execute(
            update(User)
            .where(User.daily_reset != today)
            .values(daily_count=0, daily_reset=today)
        )
        await self.session.commit()

    async def make_premium(self, user_id: int, premium_until: datetime | None = None) -> None:
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_premium=True, premium_until=premium_until)
        )
        await self.session.commit()
