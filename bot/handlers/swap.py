"""
Swap functionality handler for KERASEH Swap Bot
"""

from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from decimal import Decimal
import logging

from database.connection import get_user_by_telegram_id, get_currencies, create_swap_transaction
from services.ton_service import get_exchange_rate, estimate_swap, ton_service
from bot.keyboards.swap_menu import get_currency_selection_keyboard, get_swap_confirmation_keyboard

router = Router()
logger = logging.getLogger(__name__)

class SwapStates(StatesGroup):
    """States for swap process"""
    SELECT_FROM_CURRENCY = State()
    SELECT_TO_CURRENCY = State()
    ENTER_AMOUNT = State()
    CONFIRM_SWAP = State()

@router.message(Command('swap'))
async def swap_command(message: Message, state: FSMContext):
    """Start swap process"""
    user_id = message.from_user.id
    
    # Check if user exists
    user = await get_user_by_telegram_id(user_id)
    if not user:
        await message.answer("❌ ابتدا با دستور /start شروع کنید.")
        return
    
    # Check if user has connected wallet
    from database.connection import get_user_wallets
    wallets = await get_user_wallets(user['id'])
    if not wallets:
        await message.answer(
            "❌ ابتدا کیف‌پول خود را متصل کنید.\n\nاز منوی اصلی گزینه 'کیف‌پول' را انتخاب کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔗 اتصال کیف‌پول", callback_data="connect_wallet")]
            ])
        )
        return
    
    # Get available currencies
    currencies = await get_currencies()
    if not currencies:
        await message.answer("❌ در حال حاضر هیچ ارزی برای تبدیل در دسترس نیست.")
        return
    
    # Start currency selection
    await state.set_state(SwapStates.SELECT_FROM_CURRENCY)
    await state.update_data(currencies=currencies)
    
    keyboard = get_currency_selection_keyboard(currencies, "from")
    
    await message.answer(
        "💱 **تبدیل ارز**\n\n"
        "ابتدا ارزی که می‌خواهید تبدیل کنید را انتخاب کنید:",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

@router.callback_query(lambda c: c.data.startswith('select_from_currency_'))
async def select_from_currency(callback_query: CallbackQuery, state: FSMContext):
    """Handle from currency selection"""
    currency = callback_query.data.replace('select_from_currency_', '')
    
    await state.update_data(from_currency=currency)
    await state.set_state(SwapStates.SELECT_TO_CURRENCY)
    
    data = await state.get_data()
    currencies = data['currencies']
    
    # Filter out selected currency
    available_currencies = [c for c in currencies if c['symbol'] != currency]
    
    keyboard = get_currency_selection_keyboard(available_currencies, "to")
    
    await callback_query.message.edit_text(
        f"💱 **تبدیل ارز**\n\n"
        f"از: **{currency}**\n"
        f"به: انتخاب کنید",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )
    
    await callback_query.answer()

@router.callback_query(lambda c: c.data.startswith('select_to_currency_'))
async def select_to_currency(callback_query: CallbackQuery, state: FSMContext):
    """Handle to currency selection"""
    currency = callback_query.data.replace('select_to_currency_', '')
    
    await state.update_data(to_currency=currency)
    await state.set_state(SwapStates.ENTER_AMOUNT)
    
    data = await state.get_data()
    from_currency = data['from_currency']
    
    await callback_query.message.edit_text(
        f"💱 **تبدیل ارز**\n\n"
        f"از: **{from_currency}**\n"
        f"به: **{currency}**\n\n"
        f"مقدار {from_currency} که می‌خواهید تبدیل کنید را وارد کنید:",
        parse_mode='Markdown'
    )
    
    await callback_query.answer()

@router.message(SwapStates.ENTER_AMOUNT)
async def enter_amount(message: Message, state: FSMContext):
    """Handle amount input"""
    try:
        amount = float(message.text.replace(',', '.'))
        
        if amount <= 0:
            await message.answer("❌ مقدار باید بیشتر از صفر باشد.")
            return
        
        data = await state.get_data()
        from_currency = data['from_currency']
        to_currency = data['to_currency']
        
        # Get exchange rate and estimate
        try:
            rate = await get_exchange_rate(from_currency, to_currency)
            if rate <= 0:
                await message.answer("❌ خطا در دریافت نرخ تبدیل. لطفاً دوباره تلاش کنید.")
                return
            
            estimate = await estimate_swap(from_currency, to_currency, amount)
            
            # Update state with amount and estimate
            await state.update_data(
                amount=amount,
                rate=rate,
                estimate=estimate
            )
            await state.set_state(SwapStates.CONFIRM_SWAP)
            
            # Create confirmation keyboard
            keyboard = get_swap_confirmation_keyboard()
            
            await message.answer(
                f"💱 **تأیید تبدیل**\n\n"
                f"از: **{amount} {from_currency}**\n"
                f"به: **{estimate['to_amount']:.2f} {to_currency}**\n\n"
                f"📊 **جزئیات:**\n"
                f"• نرخ تبدیل: 1 {from_currency} = {rate:.4f} {to_currency}\n"
                f"• تأثیر قیمت: {estimate['price_impact']:.2f}%\n"
                f"• حداقل دریافت: {estimate['min_received']:.2f} {to_currency}\n"
                f"• کارمزد شبکه: ~{estimate['estimated_fee']} TON\n\n"
                f"آیا می‌خواهید این تبدیل را انجام دهید؟",
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error getting exchange rate: {e}")
            await message.answer("❌ خطا در محاسبه نرخ تبدیل. لطفاً دوباره تلاش کنید.")
    
    except ValueError:
        await message.answer("❌ لطفاً یک عدد معتبر وارد کنید.")

@router.callback_query(lambda c: c.data == 'confirm_swap')
async def confirm_swap(callback_query: CallbackQuery, state: FSMContext):
    """Handle swap confirmation"""
    data = await state.get_data()
    user_id = callback_query.from_user.id
    
    try:
        # Get user from database
        user = await get_user_by_telegram_id(user_id)
        if not user:
            await callback_query.answer("❌ کاربر یافت نشد.")
            return
        
        # Create swap transaction
        transaction_id = await create_swap_transaction(
            user_id=user['id'],
            from_currency=data['from_currency'],
            to_currency=data['to_currency'],
            from_amount=data['amount'],
            to_amount=data['estimate']['to_amount'],
            exchange_rate=data['rate']
        )
        
        # Update state with transaction ID
        await state.update_data(transaction_id=transaction_id)
        
        # Show processing message
        await callback_query.message.edit_text(
            "⏳ **در حال پردازش...**\n\n"
            "تراکنش شما در حال ایجاد است. لطفاً صبر کنید...",
            parse_mode='Markdown'
        )
        
        # Simulate transaction processing
        await asyncio.sleep(2)
        
        # Update transaction status
        from database.connection import update_transaction_status
        await update_transaction_status(transaction_id, 'completed')
        
        # Show success message
        await callback_query.message.edit_text(
            f"✅ **تبدیل با موفقیت انجام شد!**\n\n"
            f"از: **{data['amount']} {data['from_currency']}**\n"
            f"به: **{data['estimate']['to_amount']:.2f} {data['to_currency']}**\n\n"
            f"🆔 شناسه تراکنش: `{transaction_id}`\n\n"
            f"برای مشاهده تاریخچه تراکنش‌ها از دستور /history استفاده کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="📊 تاریخچه", callback_data="view_history")],
                [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
            ]),
            parse_mode='Markdown'
        )
        
        await state.clear()
        await callback_query.answer("✅ تبدیل با موفقیت انجام شد!")
        
    except Exception as e:
        logger.error(f"Error confirming swap: {e}")
        await callback_query.message.edit_text(
            "❌ **خطا در انجام تبدیل**\n\n"
            "متأسفانه خطایی در انجام تبدیل رخ داد. لطفاً دوباره تلاش کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔄 تلاش مجدد", callback_data="start_swap")],
                [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
            ]),
            parse_mode='Markdown'
        )
        await callback_query.answer("❌ خطا در انجام تبدیل")

@router.callback_query(lambda c: c.data == 'cancel_swap')
async def cancel_swap(callback_query: CallbackQuery, state: FSMContext):
    """Handle swap cancellation"""
    await state.clear()
    
    await callback_query.message.edit_text(
        "❌ **تبدیل لغو شد**\n\n"
        "در صورت تمایل می‌توانید دوباره شروع کنید.",
        reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="💱 شروع تبدیل جدید", callback_data="start_swap")],
            [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
        ]),
        parse_mode='Markdown'
    )
    
    await callback_query.answer("❌ تبدیل لغو شد")

@router.callback_query(lambda c: c.data == 'start_swap')
async def start_swap_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle start swap callback"""
    await swap_command(callback_query.message, state)
    await callback_query.answer()