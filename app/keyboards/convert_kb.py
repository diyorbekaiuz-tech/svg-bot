from aiogram import Router, types
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_convert_modes_kb(is_premium: bool = False):
    builder = InlineKeyboardBuilder()
    
    builder.button(text="⚡ Fast", callback_data="mode_fast")
    builder.button(text="🎯 High Quality", callback_data="mode_high_quality")
    builder.button(text="🏷 Logo", callback_data="mode_logo")
    
    premium_text = "💎 Gradient Premium" if is_premium else "💎 Gradient Premium 🔒"
    builder.button(text=premium_text, callback_data="mode_gradient_premium")
    
    builder.adjust(2, 2)
    return builder.as_markup()
