from aiogram import Router, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from app.database.engine import AsyncSessionLocal
from app.database.repositories.conversion_repo import ConversionRepository
from app.database.repositories.user_repo import UserRepository

router = Router()

def get_history_kb(page: int, total_pages: int):
    builder = InlineKeyboardBuilder()
    
    if page > 1:
        builder.button(text="⬅️", callback_data=f"history_page_{page-1}")
    if page < total_pages:
        builder.button(text="➡️", callback_data=f"history_page_{page+1}")
        
    if len(builder.buttons) > 0:
        builder.adjust(2)
        return builder.as_markup()
    return None

async def show_history(message_or_query, page: int = 1):
    user_id = message_or_query.from_user.id
    items_per_page = 5
    offset = (page - 1) * items_per_page
    
    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_user_by_telegram_id(user_id)
        
        if not user:
            text = "Sizda hali tarix yo'q."
            if isinstance(message_or_query, types.Message):
                await message_or_query.answer(text)
            else:
                await message_or_query.message.edit_text(text)
            return

        conversion_repo = ConversionRepository(session)
        conversions = await conversion_repo.get_user_conversions(user.id, limit=items_per_page, offset=offset)
        
        # We need total count for proper pagination, but let's do a simple check for now
        total_items = len(await conversion_repo.get_user_conversions(user.id, limit=100)) # basic hack
        total_pages = (total_items + items_per_page - 1) // items_per_page

        if not conversions:
            text = "Sizda hali tarix yo'q."
            if isinstance(message_or_query, types.Message):
                await message_or_query.answer(text)
            else:
                await message_or_query.message.edit_text(text)
            return

        text = f"📜 <b>Sizning konversiyalar tarixingiz (Sahifa {page}/{total_pages})</b>\n\n"
        for idx, conv in enumerate(conversions, 1):
            status_emoji = "✅" if conv.status == "done" else ("❌" if conv.status == "failed" else "⏳")
            text += f"{idx}. {conv.original_filename} ({conv.mode})\n"
            text += f"   Status: {status_emoji}\n"
            text += f"   Sana: {conv.created_at.strftime('%Y-%m-%d %H:%M')}\n\n"

        kb = get_history_kb(page, total_pages)
        
        if isinstance(message_or_query, types.Message):
            await message_or_query.answer(text, reply_markup=kb)
        else:
            await message_or_query.message.edit_text(text, reply_markup=kb)

@router.message(Command("history"))
async def cmd_history(message: types.Message):
    await show_history(message, page=1)

@router.callback_query(lambda c: c.data and c.data.startswith('history_page_'))
async def process_history_page(callback_query: types.CallbackQuery):
    page = int(callback_query.data.split('_')[-1])
    await show_history(callback_query, page=page)
    await callback_query.answer()
