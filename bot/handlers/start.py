"""
Start command handler for KERASEH Swap Bot
"""

from aiogram import Router, types
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database.connection import get_user_by_telegram_id, create_user
from bot.keyboards.main_menu import get_main_menu_keyboard

router = Router()

@router.message(CommandStart())
async def start_command(message: Message, state: FSMContext):
    """Handle /start command"""
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name
    
    # Clear any existing state
    await state.clear()
    
    # Check if user exists in database
    user = await get_user_by_telegram_id(user_id)
    
    if not user:
        # Create new user
        try:
            await create_user(
                telegram_id=user_id,
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            welcome_text = f"""
🎉 **خوش آمدید به KERASEH Swap Bot!**

سلام {first_name}! 👋

این ربات امکان تبدیل امن و سریع ارزهای دیجیتال در شبکه TON را فراهم می‌کند.

**امکانات اصلی:**
🔹 تبدیل TON به USDT و بالعکس
🔹 تبدیل به توکن KRA
🔹 اتصال امن کیف‌پول TON
🔹 نرخ‌های لحظه‌ای
🔹 تراکنش‌های شفاف

برای شروع، ابتدا کیف‌پول خود را متصل کنید.
            """
        except Exception as e:
            welcome_text = f"""
🎉 **خوش آمدید به KERASEH Swap Bot!**

سلام {first_name}! 👋

برای شروع، ابتدا کیف‌پول خود را متصل کنید.
            """
    else:
        # Existing user
        welcome_text = f"""
🎉 **خوش آمدید مجدد!**

سلام {first_name}! 👋

آماده‌اید تا تراکنش‌های جدید انجام دهید؟
        """
    
    # Create main menu keyboard
    keyboard = get_main_menu_keyboard()
    
    await message.answer(
        welcome_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

@router.callback_query(lambda c: c.data == 'main_menu')
async def main_menu_callback(callback_query: types.CallbackQuery, state: FSMContext):
    """Handle main menu callback"""
    await state.clear()
    
    welcome_text = """
🎯 **منوی اصلی**

یکی از گزینه‌های زیر را انتخاب کنید:
    """
    
    keyboard = get_main_menu_keyboard()
    
    await callback_query.message.edit_text(
        welcome_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )
    
    await callback_query.answer()

@router.message(Command('menu'))
async def menu_command(message: Message, state: FSMContext):
    """Handle /menu command"""
    await state.clear()
    
    welcome_text = """
🎯 **منوی اصلی**

یکی از گزینه‌های زیر را انتخاب کنید:
    """
    
    keyboard = get_main_menu_keyboard()
    
    await message.answer(
        welcome_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )