"""
Admin commands handler for KERASEH Swap Bot
"""

from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.connection import get_user_by_telegram_id, get_admin_users, get_user_stats, get_transaction_stats
from bot.keyboards.main_menu import get_admin_menu_keyboard, get_back_to_main_keyboard

router = Router()

@router.message(Command('admin'))
async def admin_command(message: Message, state: FSMContext):
    """Handle /admin command"""
    await state.clear()
    
    user_id = message.from_user.id
    
    # Check if user exists and is admin
    user = await get_user_by_telegram_id(user_id)
    if not user:
        await message.answer("❌ ابتدا با دستور /start شروع کنید.")
        return
    
    if not user.get('is_admin', False):
        await message.answer("❌ شما دسترسی ادمین ندارید.")
        return
    
    # Get admin statistics
    try:
        user_stats = await get_user_stats()
        transaction_stats = await get_transaction_stats()
        
        admin_text = f"""
👑 **پنل ادمین KERASEH Swap Bot**

📊 **آمار کاربران:**
• کل کاربران: {user_stats.get('total_users', 0)}
• کاربران فعال: {user_stats.get('active_users', 0)}
• کاربران مسدود: {user_stats.get('suspended_users', 0)}
• ادمین‌ها: {user_stats.get('admin_users', 0)}

💱 **آمار تراکنش‌ها:**
• کل تراکنش‌ها: {transaction_stats.get('total_transactions', 0)}
• تراکنش‌های موفق: {transaction_stats.get('completed_transactions', 0)}
• تراکنش‌های ناموفق: {transaction_stats.get('failed_transactions', 0)}
• حجم کل: {transaction_stats.get('total_volume', 0):.2f}

یکی از گزینه‌های زیر را انتخاب کنید:
        """
        
        keyboard = get_admin_menu_keyboard()
        
        await message.answer(
            admin_text,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        await message.answer(
            "❌ خطا در دریافت آمار ادمین.",
            reply_markup=get_back_to_main_keyboard(),
            parse_mode='Markdown'
        )

@router.callback_query(lambda c: c.data == 'admin_users')
async def admin_users_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle admin users callback"""
    user_id = callback_query.from_user.id
    
    # Check admin access
    user = await get_user_by_telegram_id(user_id)
    if not user or not user.get('is_admin', False):
        await callback_query.answer("❌ دسترسی ادمین ندارید.")
        return
    
    # Get admin users list
    try:
        admin_users = await get_admin_users()
        
        if not admin_users:
            await callback_query.message.edit_text(
                "👥 **مدیریت کاربران**\n\n"
                "هیچ ادمینی یافت نشد.",
                reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                    [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
                ]),
                parse_mode='Markdown'
            )
            return
        
        users_text = "👥 **لیست ادمین‌ها**\n\n"
        
        for i, admin_user in enumerate(admin_users, 1):
            users_text += f"**{i}. {admin_user['first_name']} {admin_user.get('last_name', '')}**\n"
            users_text += f"Username: @{admin_user.get('username', 'N/A')}\n"
            users_text += f"Telegram ID: {admin_user['telegram_id']}\n"
            users_text += f"وضعیت: {admin_user['status']}\n"
            users_text += f"تاریخ عضویت: {admin_user['join_date'][:10]}\n\n"
        
        keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
        ])
        
        await callback_query.message.edit_text(
            users_text,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        await callback_query.message.edit_text(
            "❌ خطا در دریافت لیست ادمین‌ها.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
            ]),
            parse_mode='Markdown'
        )
    
    await callback_query.answer()

@router.callback_query(lambda c: c.data == 'admin_stats')
async def admin_stats_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle admin stats callback"""
    user_id = callback_query.from_user.id
    
    # Check admin access
    user = await get_user_by_telegram_id(user_id)
    if not user or not user.get('is_admin', False):
        await callback_query.answer("❌ دسترسی ادمین ندارید.")
        return
    
    # Get detailed statistics
    try:
        user_stats = await get_user_stats()
        transaction_stats = await get_transaction_stats()
        
        stats_text = f"""
📊 **آمار تفصیلی سیستم**

👥 **آمار کاربران:**
• کل کاربران: {user_stats.get('total_users', 0)}
• کاربران فعال: {user_stats.get('active_users', 0)}
• کاربران مسدود: {user_stats.get('suspended_users', 0)}
• ادمین‌ها: {user_stats.get('admin_users', 0)}

💱 **آمار تراکنش‌ها:**
• کل تراکنش‌ها: {transaction_stats.get('total_transactions', 0)}
• تراکنش‌های موفق: {transaction_stats.get('completed_transactions', 0)}
• تراکنش‌های ناموفق: {transaction_stats.get('failed_transactions', 0)}
• حجم کل: {transaction_stats.get('total_volume', 0):.2f}

📈 **نرخ موفقیت:**
• نرخ موفقیت تراکنش‌ها: {(transaction_stats.get('completed_transactions', 0) / max(transaction_stats.get('total_transactions', 1), 1)) * 100:.1f}%
        """
        
        keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔄 بروزرسانی", callback_data="admin_stats")],
            [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
        ])
        
        await callback_query.message.edit_text(
            stats_text,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        await callback_query.message.edit_text(
            "❌ خطا در دریافت آمار.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
            ]),
            parse_mode='Markdown'
        )
    
    await callback_query.answer()

@router.callback_query(lambda c: c.data == 'admin_menu')
async def admin_menu_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle admin menu callback"""
    await admin_command(callback_query.message, state)
    await callback_query.answer()

@router.callback_query(lambda c: c.data == 'admin_currencies')
async def admin_currencies_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle admin currencies callback"""
    user_id = callback_query.from_user.id
    
    # Check admin access
    user = await get_user_by_telegram_id(user_id)
    if not user or not user.get('is_admin', False):
        await callback_query.answer("❌ دسترسی ادمین ندارید.")
        return
    
    # Get currencies
    try:
        from database.connection import get_currencies
        currencies = await get_currencies()
        
        currencies_text = "💱 **مدیریت ارزها**\n\n"
        
        for currency in currencies:
            currencies_text += f"**{currency['symbol']} - {currency['name']}**\n"
            currencies_text += f"آدرس Jetton: `{currency.get('jetton_address', 'N/A')}`\n"
            currencies_text += f"وضعیت: {'فعال' if currency['is_active'] else 'غیرفعال'}\n"
            currencies_text += f"حداقل: {currency.get('min_swap_amount', 0)}\n"
            currencies_text += f"حداکثر: {currency.get('max_swap_amount', 0)}\n\n"
        
        keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
        ])
        
        await callback_query.message.edit_text(
            currencies_text,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        await callback_query.message.edit_text(
            "❌ خطا در دریافت لیست ارزها.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
            ]),
            parse_mode='Markdown'
        )
    
    await callback_query.answer()

@router.callback_query(lambda c: c.data == 'admin_settings')
async def admin_settings_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle admin settings callback"""
    user_id = callback_query.from_user.id
    
    # Check admin access
    user = await get_user_by_telegram_id(user_id)
    if not user or not user.get('is_admin', False):
        await callback_query.answer("❌ دسترسی ادمین ندارید.")
        return
    
    # Get system settings
    try:
        from database.connection import get_setting
        settings = {
            'min_swap_amount_ton': await get_setting('min_swap_amount_ton'),
            'max_swap_amount_ton': await get_setting('max_swap_amount_ton'),
            'default_slippage': await get_setting('default_slippage'),
            'swap_fee_percentage': await get_setting('swap_fee_percentage'),
            'maintenance_mode': await get_setting('maintenance_mode'),
        }
        
        settings_text = "⚙️ **تنظیمات سیستم**\n\n"
        
        for key, value in settings.items():
            if value:
                settings_text += f"**{key}:** {value}\n"
        
        keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
        ])
        
        await callback_query.message.edit_text(
            settings_text,
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        await callback_query.message.edit_text(
            "❌ خطا در دریافت تنظیمات.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="admin_menu")]
            ]),
            parse_mode='Markdown'
        )
    
    await callback_query.answer()