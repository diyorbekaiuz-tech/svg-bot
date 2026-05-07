from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database.models import Payment

class PaymentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_payment(self, user_id: int, charge_id: str, amount_stars: int, payload: str) -> Payment:
        payment = Payment(
            user_id=user_id,
            telegram_payment_charge_id=charge_id,
            amount_stars=amount_stars,
            payload=payload,
            status="completed"
        )
        self.session.add(payment)
        await self.session.commit()
        await self.session.refresh(payment)
        return payment

    async def payment_exists(self, charge_id: str) -> bool:
        result = await self.session.execute(
            select(Payment).where(Payment.telegram_payment_charge_id == charge_id)
        )
        return result.scalars().first() is not None
