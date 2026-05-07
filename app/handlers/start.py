from aiogram import Router, types
from aiogram.filters import CommandStart, Command

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Salom! Men Image to SVG botiman.\n\n"
        "Mengga istalgan rasmni (PNG, JPG, WebP) yuboring va men uni "
        "vektorli SVG formatiga o'tkazib beraman.\n\n"
        "Boshlash uchun rasm yuboring!"
    )

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "📚 <b>Yordam</b>\n\n"
        "Men orqali rasmlarni SVG ga o'tkazish mumkin.\n"
        "Asosiy buyruqlar:\n"
        "/start - Botni ishga tushirish\n"
        "/history - Oxirgi konversiyalar tarixi\n"
        "/premium - Premium obuna xarid qilish\n"
        "/help - Shu xabar"
    )
