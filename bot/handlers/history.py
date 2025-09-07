"""
Transaction history handler for KERASEH Swap Bot
"""

from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from datetime import datetime

from database.connection import get_user_by_telegram_id, get_user_transactions
from bot.keyboards.main_menu import get_back_to_main_keyboard

router = Router()

@router.message(Command('history'))
async def history_command(message: Message, state: FSMContext):
    """Handle /history command"""
    await state.clear()
    
    user_id = message.from_user.id
    
    # Check if user exists
    user = await get_user_by_telegram_id(user_id)
    if not user:
        await message.answer("❌ ابتدا با دستور /start شروع کنید.")
        return
    
    # Get user transactions
    transactions = await get_user_transactions(user['id'], limit=10)
    
    if not transactions:
        await message.answer(
            "📊 **تاریخچه تراکنش‌ها**\n\n"
            "هنوز هیچ تراکنشی انجام نداده‌اید.\n\n"
            "برای شروع تبدیل ارز از منوی اصلی استفاده کنید.",
            reply_markup=types.InlineKeyboardMarkup(inline_keyboard=[
                [types.InlineKeyboardButton(text="💱 شروع تبدیل", callback_data="start_swap")],
                [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
            ]),
            parse_mode='Markdown'
        )
        return
    
    # Format transactions
    history_text = "📊 **تاریخچه تراکنش‌ها**\n\n"
    
    for i, tx in enumerate(transactions, 1):
        status_emoji = {
            'completed': '✅',
            'pending': '⏳',
            'failed': '❌',
            'cancelled': '🚫'
        }.get(tx['status'], '❓')
        
        created_at = datetime.fromisoformat(tx['created_at'].replace('Z', '+00:00'))
        date_str = created_at.strftime('%Y-%m-%d %H:%M')
        
        history_text += f"**{i}. {status_emoji} {tx['from_currency']} → {tx['to_currency']}**\n"
        history_text += f"مقدار: {tx['from_amount']} {tx['from_currency']} → {tx['to_amount']} {tx['to_currency']}\n"
        history_text += f"نرخ: {tx['exchange_rate']:.4f}\n"
        history_text += f"تاریخ: {date_str}\n"
        history_text += f"وضعیت: {tx['status']}\n"
        
        if tx['ton_tx_hash']:
            history_text += f"TX: `{tx['ton_tx_hash'][:20]}...`\n"
        
        history_text += "\n"
    
    # Add pagination and refresh buttons
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [
            types.InlineKeyboardButton(text="🔄 بروزرسانی", callback_data="refresh_history"),
            types.InlineKeyboardButton(text="📊 جزئیات بیشتر", callback_data="detailed_history")
        ],
        [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
    ])
    
    await message.answer(
        history_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

@router.callback_query(lambda c: c.data == 'view_history')
async def view_history_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle view history callback"""
    await history_command(callback_query.message, state)
    await callback_query.answer()

@router.callback_query(lambda c: c.data == 'refresh_history')
async def refresh_history_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle refresh history callback"""
    await history_command(callback_query.message, state)
    await callback_query.answer("🔄 تاریخچه بروزرسانی شد!")

@router.callback_query(lambda c: c.data == 'detailed_history')
async def detailed_history_callback(callback_query: CallbackQuery, state: FSMContext):
    """Handle detailed history callback"""
    user_id = callback_query.from_user.id
    
    # Get user transactions with more details
    user = await get_user_by_telegram_id(user_id)
    if not user:
        await callback_query.answer("❌ کاربر یافت نشد.")
        return
    
    transactions = await get_user_transactions(user['id'], limit=20)
    
    if not transactions:
        await callback_query.answer("❌ هیچ تراکنشی یافت نشد.")
        return
    
    # Create detailed history message
    detailed_text = "📊 **تاریخچه تفصیلی تراکنش‌ها**\n\n"
    
    for i, tx in enumerate(transactions, 1):
        status_emoji = {
            'completed': '✅',
            'pending': '⏳',
            'failed': '❌',
            'cancelled': '🚫'
        }.get(tx['status'], '❓')
        
        created_at = datetime.fromisoformat(tx['created_at'].replace('Z', '+00:00'))
        date_str = created_at.strftime('%Y-%m-%d %H:%M:%S')
        
        detailed_text += f"**{i}. {status_emoji} تراکنش #{tx['id'][:8]}**\n"
        detailed_text += f"از: {tx['from_currency']} به: {tx['to_currency']}\n"
        detailed_text += f"مقدار: {tx['from_amount']} → {tx['to_amount']}\n"
        detailed_text += f"نرخ: {tx['exchange_rate']:.6f}\n"
        detailed_text += f"تاریخ: {date_str}\n"
        detailed_text += f"وضعیت: {tx['status']}\n"
        
        if tx['ton_tx_hash']:
            detailed_text += f"TX Hash: `{tx['ton_tx_hash']}`\n"
        
        if tx['ton_tx_fee']:
            detailed_text += f"کارمزد: {tx['ton_tx_fee']} TON\n"
        
        detailed_text += "\n"
    
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔙 بازگشت", callback_data="view_history")],
        [types.InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")]
    ])
    
    await callback_query.message.edit_text(
        detailed_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )
    
    await callback_query.answer()