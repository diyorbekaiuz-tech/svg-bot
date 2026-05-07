from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, desc
from app.database.models import Conversion

class ConversionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_conversion(self, user_id: int, original_filename: str, original_format: str, mode: str, file_size_original: int) -> Conversion:
        conversion = Conversion(
            user_id=user_id,
            original_filename=original_filename,
            original_format=original_format,
            mode=mode,
            file_size_original=file_size_original,
            status="pending"
        )
        self.session.add(conversion)
        await self.session.commit()
        await self.session.refresh(conversion)
        return conversion

    async def get_conversion(self, conversion_id: int) -> Conversion | None:
        result = await self.session.execute(select(Conversion).where(Conversion.id == conversion_id))
        return result.scalars().first()

    async def update_status(self, conversion_id: int, status: str, **kwargs) -> None:
        await self.session.execute(
            update(Conversion)
            .where(Conversion.id == conversion_id)
            .values(status=status, **kwargs)
        )
        await self.session.commit()

    async def get_user_conversions(self, user_id: int, limit: int = 10, offset: int = 0) -> list[Conversion]:
        result = await self.session.execute(
            select(Conversion)
            .where(Conversion.user_id == user_id)
            .order_by(desc(Conversion.created_at))
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def get_pending_conversions(self) -> list[Conversion]:
        result = await self.session.execute(
            select(Conversion).where(Conversion.status == "pending")
        )
        return list(result.scalars().all())
