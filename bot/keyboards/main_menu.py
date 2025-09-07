"""
Main menu keyboards for KERASEH Swap Bot
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Get main menu keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💱 تبدیل ارز", callback_data="start_swap"),
            InlineKeyboardButton(text="🔗 کیف‌پول", callback_data="wallet_menu")
        ],
        [
            InlineKeyboardButton(text="💰 موجودی", callback_data="view_balance"),
            InlineKeyboardButton(text="📊 تاریخچه", callback_data="view_history")
        ],
        [
            InlineKeyboardButton(text="❓ راهنما", callback_data="help_menu"),
            InlineKeyboardButton(text="⚙️ تنظیمات", callback_data="settings_menu")
        ]
    ])
    return keyboard

def get_admin_menu_keyboard() -> InlineKeyboardMarkup:
    """Get admin menu keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👥 مدیریت کاربران", callback_data="admin_users"),
            InlineKeyboardButton(text="💱 مدیریت ارزها", callback_data="admin_currencies")
        ],
        [
            InlineKeyboardButton(text="📊 آمار", callback_data="admin_stats"),
            InlineKeyboardButton(text="⚙️ تنظیمات سیستم", callback_data="admin_settings")
        ],
        [
            InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")
        ]
    ])
    return keyboard

def get_back_to_main_keyboard() -> InlineKeyboardMarkup:
    """Get back to main menu keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
    ])
    return keyboard