"""
Wallet management handler for KERASEH Swap Bot
"""

from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import logging

from database.connection import get_user_by_telegram_id, get_user_wallets, add_user_wallet, set_primary_wallet
from services.ton_service import ton_service, validate_wallet_address
from bot.keyboards.wallet_menu import get_wallet_menu_keyboard, get_wallet_connection_keyboard

router = Router()
logger = logging.getLogger(__name__)

class WalletStates(StatesGroup):
    """States for wallet management"""
    ENTER_WALLET_ADDRESS = State()
    CONFIRM_WALLET = State()

@router.message(Command('wallet'))
async def wallet_command(message: Message, state: FSMContext):
    """Show wallet management menu"""
    user_id = message.from_user.id
    
    # Check if user exists
    user = await get_user_by_telegram_id(user_id)
    if not user:
        await message.answer("❌ ابتدا با دستور /start شروع کنید.")
        return
    
    # Get user wallets
    wallets = await get_user_wallets(user['id'])
    
    if not wallets:
        # No wallets connected
        keyboard = get_wallet_connection_keyboard()
        await message.answer(
            "🔗 **مدیریت کیف‌پول**\n\n"
            "هنوز هیچ کیف‌پولی متصل نشده است.\n\n"
            "برای شروع، کیف‌پول TON خود را متصل کنید:",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
    else:
        # Show connected wallets
        keyboard = get_wallet_menu_keyboard(wallets)
        wallet_list = "\n".join([
            f"• {wallet['wallet_address'][:10]}...{wallet['wallet_address'][-10:]} {'(اصلی)' if wallet['is_primary'] else ''}"
            for wallet in wallets
        ])
        
        await message.answer(
            f"🔗 **کیف‌پول‌های متصل**\n\n{wallet_list}\n\n"
            "یکی از گزینه‌های زیر را انتخاب کنید:",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )

@router.callback_query(lambda c: c.data == 'connect_wallet')
async def connect_wallet(callback_query: CallbackQuery, state: FSMContext):
    """Start wallet connection process"""
    await state.set_state(WalletStates.ENTER_WALLET_ADDRESS)
    
    await callback_query.message.edit_text(
        "🔗 **اتصال کیف‌پول**\n\n"
        "آدرس کیف‌پول TON خود را وارد کنید:\n\n"
        "مثال: `EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A`\n\n"
        "⚠️ **توجه:** آدرس باید معتبر و متعلق به شبکه TON باشد.",
        reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="❌ لغو", callback_data="cancel_wallet_connection")]
        ]),
        parse_mode='Markdown'
    )
    
    await callback_query.answer()

@router.message(WalletStates.ENTER_WALLET_ADDRESS)
async def enter_wallet_address(message: Message, state: FSMContext):
    """Handle wallet address input"""
    wallet_address = message.text.strip()
    
    # Validate wallet address
    is_valid = await validate_wallet_address(wallet_address)
    
    if not is_valid:
        await message.answer(
            "❌ **آدرس کیف‌پول نامعتبر**\n\n"
            "لطفاً یک آدرس کیف‌پول TON معتبر وارد کنید.\n\n"
            "مثال: `EQC_w_3oY1B6A2w7_x04v3K-8QeZHrC6jPjY-o-vj0-s-A`",
            parse_mode='Markdown'
        )
        return
    
    # Check if wallet is already connected
    user_id = message.from_user.id
    user = await get_user_by_telegram_id(user_id)
    existing_wallets = await get_user_wallets(user['id'])
    
    if any(wallet['wallet_address'] == wallet_address for wallet in existing_wallets):
        await message.answer(
            "⚠️ **این کیف‌پول قبلاً متصل شده است**\n\n"
            "لطفاً آدرس کیف‌پول دیگری وارد کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔗 اتصال کیف‌پول جدید", callback_data="connect_wallet")],
                [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
            ]),
            parse_mode='Markdown'
        )
        return
    
    # Get wallet info
    try:
        wallet_info = await ton_service.get_wallet_info(wallet_address)
        
        await state.update_data(
            wallet_address=wallet_address,
            wallet_info=wallet_info
        )
        await state.set_state(WalletStates.CONFIRM_WALLET)
        
        # Show wallet confirmation
        keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="✅ تأیید اتصال", callback_data="confirm_wallet")],
            [types.InlineKeyboardButton(text="❌ لغو", callback_data="cancel_wallet_connection")]
        ])
        
        await message.answer(
            f"🔗 **تأیید کیف‌پول**\n\n"
            f"آدرس: `{wallet_address}`\n"
            f"موجودی TON: {wallet_info.get('ton_balance', 0):.2f}\n"
            f"موجودی کل (USD): ${wallet_info.get('total_balance_usd', 0):.2f}\n\n"
            f"آیا می‌خواهید این کیف‌پول را متصل کنید؟",
            reply_markup=keyboard,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        logger.error(f"Error getting wallet info: {e}")
        await message.answer(
            "❌ **خطا در دریافت اطلاعات کیف‌پول**\n\n"
            "نمی‌توان اطلاعات کیف‌پول را دریافت کرد. لطفاً دوباره تلاش کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔄 تلاش مجدد", callback_data="connect_wallet")],
                [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
            ]),
            parse_mode='Markdown'
        )

@router.callback_query(lambda c: c.data == 'confirm_wallet')
async def confirm_wallet(callback_query: CallbackQuery, state: FSMContext):
    """Confirm wallet connection"""
    data = await state.get_data()
    wallet_address = data['wallet_address']
    user_id = callback_query.from_user.id
    
    try:
        # Get user from database
        user = await get_user_by_telegram_id(user_id)
        if not user:
            await callback_query.answer("❌ کاربر یافت نشد.")
            return
        
        # Add wallet to database
        wallet_id = await add_user_wallet(
            user_id=user['id'],
            wallet_address=wallet_address,
            wallet_type='ton'
        )
        
        # Set as primary if it's the first wallet
        existing_wallets = await get_user_wallets(user['id'])
        if len(existing_wallets) == 1:
            await set_primary_wallet(user['id'], wallet_id)
        
        await state.clear()
        
        await callback_query.message.edit_text(
            f"✅ **کیف‌پول با موفقیت متصل شد!**\n\n"
            f"آدرس: `{wallet_address}`\n\n"
            f"حالا می‌توانید از امکانات تبدیل ارز استفاده کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="💱 شروع تبدیل", callback_data="start_swap")],
                [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
            ]),
            parse_mode='Markdown'
        )
        
        await callback_query.answer("✅ کیف‌پول متصل شد!")
        
    except Exception as e:
        logger.error(f"Error confirming wallet: {e}")
        await callback_query.message.edit_text(
            "❌ **خطا در اتصال کیف‌پول**\n\n"
            "متأسفانه خطایی در اتصال کیف‌پول رخ داد. لطفاً دوباره تلاش کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔄 تلاش مجدد", callback_data="connect_wallet")],
                [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
            ]),
            parse_mode='Markdown'
        )
        await callback_query.answer("❌ خطا در اتصال کیف‌پول")

@router.callback_query(lambda c: c.data == 'cancel_wallet_connection')
async def cancel_wallet_connection(callback_query: CallbackQuery, state: FSMContext):
    """Cancel wallet connection"""
    await state.clear()
    
    await callback_query.message.edit_text(
        "❌ **اتصال کیف‌پول لغو شد**\n\n"
        "در صورت تمایل می‌توانید دوباره تلاش کنید.",
        reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="🔗 اتصال کیف‌پول", callback_data="connect_wallet")],
            [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
        ]),
        parse_mode='Markdown'
    )
    
    await callback_query.answer("❌ اتصال لغو شد")

@router.callback_query(lambda c: c.data.startswith('set_primary_'))
async def set_primary_wallet_callback(callback_query: CallbackQuery):
    """Set wallet as primary"""
    wallet_id = int(callback_query.data.replace('set_primary_', ''))
    user_id = callback_query.from_user.id
    
    try:
        # Get user from database
        user = await get_user_by_telegram_id(user_id)
        if not user:
            await callback_query.answer("❌ کاربر یافت نشد.")
            return
        
        # Set wallet as primary
        success = await set_primary_wallet(user['id'], wallet_id)
        
        if success:
            await callback_query.answer("✅ کیف‌پول اصلی تغییر کرد!")
            # Refresh wallet menu
            await wallet_command(callback_query.message, None)
        else:
            await callback_query.answer("❌ خطا در تغییر کیف‌پول اصلی")
            
    except Exception as e:
        logger.error(f"Error setting primary wallet: {e}")
        await callback_query.answer("❌ خطا در تغییر کیف‌پول اصلی")

@router.callback_query(lambda c: c.data.startswith('disconnect_wallet_'))
async def disconnect_wallet_callback(callback_query: CallbackQuery):
    """Disconnect wallet"""
    wallet_id = int(callback_query.data.replace('disconnect_wallet_', ''))
    user_id = callback_query.from_user.id
    
    try:
        # Get user from database
        user = await get_user_by_telegram_id(user_id)
        if not user:
            await callback_query.answer("❌ کاربر یافت نشد.")
            return
        
        # Disconnect wallet (set as inactive)
        from database.connection import db_manager
        await db_manager.execute_command(
            "UPDATE user_wallets SET is_active = FALSE WHERE id = $1 AND user_id = $2",
            (wallet_id, user['id'])
        )
        
        await callback_query.answer("✅ کیف‌پول قطع شد!")
        # Refresh wallet menu
        await wallet_command(callback_query.message, None)
        
    except Exception as e:
        logger.error(f"Error disconnecting wallet: {e}")
        await callback_query.answer("❌ خطا در قطع کیف‌پول")