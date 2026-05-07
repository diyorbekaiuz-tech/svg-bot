import os
import asyncio
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile
from app.states.convert_state import ConvertState
from app.keyboards.convert_kb import get_convert_modes_kb
from app.workers.convert_task import convert_image_task
from app.config import settings
from app.database.engine import AsyncSessionLocal
from app.database.repositories.conversion_repo import ConversionRepository
from app.database.repositories.user_repo import UserRepository

router = Router()

@router.message(F.photo | F.document)
async def handle_image_upload(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    
    # 1. Determine file ID
    if message.photo:
        file_id = message.photo[-1].file_id
        original_format = "jpg"
        file_name = f"photo_{message.date.strftime('%Y%m%d_%H%M%S')}.jpg"
    elif message.document:
        if not message.document.mime_type.startswith('image/'):
            await message.answer("Iltimos, faqat rasm faylini yuboring (PNG, JPG, WebP).")
            return
        file_id = message.document.file_id
        original_format = message.document.mime_type.split('/')[-1]
        file_name = message.document.file_name or f"doc_{message.date.strftime('%Y%m%d_%H%M%S')}.{original_format}"
    else:
        return

    # 2. Get file info and download
    file_info = await message.bot.get_file(file_id)
    file_size = file_info.file_size
    
    # Create unique upload path
    upload_dir = settings.media_dir / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / f"{message.message_id}_{file_name}"
    
    await message.answer("Rasm yuklanmoqda... ⏳")
    await message.bot.download_file(file_info.file_path, destination=file_path)

    # 3. Save to DB pending
    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_user_by_telegram_id(user_id)
        if not user:
            user = await user_repo.create_user(
                telegram_id=user_id,
                full_name=message.from_user.full_name,
                username=message.from_user.username
            )
            
        conversion_repo = ConversionRepository(session)
        conversion = await conversion_repo.create_conversion(
            user_id=user.id,
            original_filename=file_name,
            original_format=original_format,
            mode="pending",
            file_size_original=file_size
        )
        is_premium = user.is_premium

    # 4. Save state
    await state.update_data(
        conversion_id=conversion.id,
        file_path=str(file_path),
        is_premium=is_premium
    )
    await state.set_state(ConvertState.choosing_mode)

    # 5. Ask for mode
    await message.answer(
        "Sifat rejimini tanlang:",
        reply_markup=get_convert_modes_kb(is_premium)
    )

@router.callback_query(F.data.startswith("mode_"), ConvertState.choosing_mode)
async def process_mode_selection(callback: types.CallbackQuery, state: FSMContext):
    mode = callback.data.replace("mode_", "")
    data = await state.get_data()
    conversion_id = data["conversion_id"]
    file_path = data["file_path"]
    is_premium = data["is_premium"]

    if mode == "gradient_premium" and not is_premium:
        await callback.answer("Bu rejim faqat Premium foydalanuvchilar uchun! 💎", show_alert=True)
        return

    await state.set_state(ConvertState.processing)
    await callback.message.edit_text("⏳ SVG ga o'tkazilmoqda... Bu biroz vaqt olishi mumkin.")

    # 1. Update DB with chosen mode
    async with AsyncSessionLocal() as session:
        conversion_repo = ConversionRepository(session)
        await conversion_repo.update_status(conversion_id, status="processing", mode=mode)

    # 2. Setup directories
    results_dir = str(settings.media_dir / "results")
    previews_dir = str(settings.media_dir / "previews")
    os.makedirs(results_dir, exist_ok=True)
    os.makedirs(previews_dir, exist_ok=True)

    # 3. Start Celery task
    task = convert_image_task.delay(
        conversion_id=conversion_id,
        input_path=file_path,
        mode=mode,
        results_dir=results_dir,
        previews_dir=previews_dir
    )

    # 4. Poll for result (or use webhooks ideally)
    while not task.ready():
        await asyncio.sleep(2)
        
    if task.successful():
        result = task.result.get("data")
        if not result:
            await callback.message.answer("Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.")
            await state.clear()
            return
            
        svg_file = FSInputFile(result["svg_path"])
        preview_file = FSInputFile(result["preview_path"])
        zip_file = FSInputFile(result["zip_path"])
        
        await callback.message.answer_photo(
            preview_file, 
            caption=f"✅ Tayyor!\n\nRejim: {mode}\nSarflandi: {result['processing_time']:.1f} s"
        )
        await callback.message.answer_document(svg_file)
        await callback.message.answer_document(zip_file)
    else:
        await callback.message.answer("Konvertatsiya vaqtida xatolik yuz berdi.")
        
    await state.clear()
