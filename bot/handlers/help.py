"""
Help command handler for KERASEH Swap Bot
"""

from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.connection import get_command_response
from bot.keyboards.main_menu import get_back_to_main_keyboard

router = Router()

@router.message(Command('help'))
async def help_command(message: Message, state: FSMContext):
    """Handle /help command"""
    await state.clear()
    
    help_text = """
📖 **راهنمای استفاده از KERASEH Swap Bot**

**🔹 دستورات اصلی:**
• `/start` - شروع و خوشامدگویی
• `/help` - راهنمای استفاده
• `/swap` - شروع فرآیند تبدیل ارز
• `/wallet` - مدیریت کیف‌پول
• `/balance` - مشاهده موجودی
• `/history` - تاریخچه تراکنش‌ها

**🔹 نحوه استفاده:**
1️⃣ ابتدا کیف‌پول TON خود را متصل کنید
2️⃣ از منوی اصلی گزینه "تبدیل ارز" را انتخاب کنید
3️⃣ ارز مبدأ و مقصد را انتخاب کنید
4️⃣ مقدار مورد نظر را وارد کنید
5️⃣ جزئیات تراکنش را بررسی و تأیید کنید

**🔹 ارزهای پشتیبانی شده:**
• TON (Toncoin)
• USDT (Tether)
• KRA (Kraken Token)

**🔹 نکات مهم:**
• تمام تراکنش‌ها در شبکه TON انجام می‌شود
• نرخ‌های تبدیل به صورت لحظه‌ای محاسبه می‌شود
• کارمزد شبکه TON از موجودی TON شما کسر می‌شود
• تراکنش‌ها غیرقابل بازگشت هستند

**🔹 پشتیبانی:**
در صورت بروز مشکل با تیم پشتیبانی تماس بگیرید.
    """
    
    keyboard = get_back_to_main_keyboard()
    
    await message.answer(
        help_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

@router.callback_query(lambda c: c.data == 'help_menu')
async def help_menu_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle help menu callback"""
    await help_command(callback_query.message, state)
    await callback_query.answer()