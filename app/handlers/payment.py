from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import LabeledPrice, PreCheckoutQuery
from app.config import settings
from app.database.engine import AsyncSessionLocal
from app.database.repositories.payment_repo import PaymentRepository
from app.database.repositories.user_repo import UserRepository
import datetime

router = Router()

@router.message(Command("premium"))
async def cmd_premium(message: types.Message):
    prices = [LabeledPrice(label="Premium Obuna (Cheksiz Gradient Premium)", amount=settings.premium_price_stars)]
    
    await message.answer_invoice(
        title="Premium Obuna",
        description="Premium orqali siz barcha cheklovlarni olib tashlaysiz va 'Gradient Premium' rejimiga ruxsat olasiz.",
        payload=f"premium_buy_{message.from_user.id}",
        currency="XTR", # Telegram Stars
        prices=prices,
        provider_token="" # Bo'sh qoldiriladi Stars uchun
    )

@router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    # Bu yerda user haqiqatan ham sotib olishi mumkinligini tekshirish mumkin
    await pre_checkout_query.answer(ok=True)

@router.message(F.successful_payment)
async def process_successful_payment(message: types.Message):
    payment_info = message.successful_payment
    charge_id = payment_info.telegram_payment_charge_id
    amount = payment_info.total_amount
    payload = payment_info.invoice_payload
    user_id = message.from_user.id

    async with AsyncSessionLocal() as session:
        payment_repo = PaymentRepository(session)
        user_repo = UserRepository(session)
        
        # Prevent double fulfillment
        if await payment_repo.payment_exists(charge_id):
            return

        user = await user_repo.get_user_by_telegram_id(user_id)
        if not user:
             user = await user_repo.create_user(
                telegram_id=user_id,
                full_name=message.from_user.full_name,
                username=message.from_user.username
            )

        # Create payment record
        await payment_repo.create_payment(
            user_id=user.id,
            charge_id=charge_id,
            amount_stars=amount,
            payload=payload
        )

        # Make user premium (e.g., for 30 days)
        premium_until = datetime.datetime.utcnow() + datetime.timedelta(days=30)
        await user_repo.make_premium(user.id, premium_until)

    await message.answer(
        "🎉 Tabriklaymiz! To'lov muvaffaqiyatli amalga oshirildi.\n\n"
        "Endi siz Premium foydalanuvchisiz va 'Gradient Premium' rejimidan foydalanishingiz mumkin."
    )
