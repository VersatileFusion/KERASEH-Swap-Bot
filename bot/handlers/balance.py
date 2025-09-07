"""
Balance handler for KERASEH Swap Bot
"""

from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.connection import get_user_by_telegram_id, get_user_wallets, get_user_balances
from services.ton_service import ton_service
from bot.keyboards.main_menu import get_back_to_main_keyboard

router = Router()

@router.message(Command('balance'))
async def balance_command(message: Message, state: FSMContext):
    """Handle /balance command"""
    await state.clear()
    
    user_id = message.from_user.id
    
    # Check if user exists
    user = await get_user_by_telegram_id(user_id)
    if not user:
        await message.answer("❌ ابتدا با دستور /start شروع کنید.")
        return
    
    # Get user wallets
    wallets = await get_user_wallets(user['id'])
    if not wallets:
        await message.answer(
            "❌ ابتدا کیف‌پول خود را متصل کنید.\n\n"
            "از منوی اصلی گزینه 'کیف‌پول' را انتخاب کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="🔗 اتصال کیف‌پول", callback_data="connect_wallet")]
            ])
        )
        return
    
    # Get balances for each wallet
    balance_text = "💰 **موجودی شما**\n\n"
    
    for wallet in wallets:
        wallet_address = wallet['wallet_address']
        is_primary = wallet['is_primary']
        
        try:
            # Get wallet info from TON network
            wallet_info = await ton_service.get_wallet_info(wallet_address)
            
            balance_text += f"🔗 **کیف‌پول {'(اصلی)' if is_primary else ''}**\n"
            balance_text += f"آدرس: `{wallet_address[:10]}...{wallet_address[-10:]}`\n"
            balance_text += f"TON: {wallet_info.get('ton_balance', 0):.2f}\n"
            
            # Add jetton balances
            jetton_balances = wallet_info.get('jetton_balances', {})
            for symbol, balance in jetton_balances.items():
                if balance > 0:
                    balance_text += f"{symbol}: {balance:.2f}\n"
            
            balance_text += f"کل (USD): ${wallet_info.get('total_balance_usd', 0):.2f}\n\n"
            
        except Exception as e:
            balance_text += f"🔗 **کیف‌پول {'(اصلی)' if is_primary else ''}**\n"
            balance_text += f"آدرس: `{wallet_address[:10]}...{wallet_address[-10:]}`\n"
            balance_text += f"❌ خطا در دریافت موجودی\n\n"
    
    # Add refresh button
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔄 بروزرسانی", callback_data="refresh_balance")],
        [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
    ])
    
    await message.answer(
        balance_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

@router.callback_query(lambda c: c.data == 'view_balance')
async def view_balance_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle view balance callback"""
    await balance_command(callback_query.message, state)
    await callback_query.answer()

@router.callback_query(lambda c: c.data == 'refresh_balance')
async def refresh_balance_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle refresh balance callback"""
    await balance_command(callback_query.message, state)
    await callback_query.answer("🔄 موجودی بروزرسانی شد!")