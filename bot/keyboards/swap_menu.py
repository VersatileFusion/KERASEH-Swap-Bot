"""
Swap menu keyboards for KERASEH Swap Bot
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict, Any

def get_currency_selection_keyboard(currencies: List[Dict[str, Any]], selection_type: str) -> InlineKeyboardMarkup:
    """Get currency selection keyboard"""
    buttons = []
    
    # Add currency buttons in rows of 2
    for i in range(0, len(currencies), 2):
        row = []
        for j in range(2):
            if i + j < len(currencies):
                currency = currencies[i + j]
                symbol = currency['symbol']
                name = currency['name']
                button_text = f"{symbol} - {name}"
                callback_data = f"select_{selection_type}_currency_{symbol}"
                row.append(InlineKeyboardButton(text=button_text, callback_data=callback_data))
        buttons.append(row)
    
    # Add cancel button
    buttons.append([InlineKeyboardButton(text="❌ لغو", callback_data="cancel_swap")])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_swap_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Get swap confirmation keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ تأیید تبدیل", callback_data="confirm_swap"),
            InlineKeyboardButton(text="❌ لغو", callback_data="cancel_swap")
        ],
        [
            InlineKeyboardButton(text="🔄 تغییر مقدار", callback_data="change_amount")
        ]
    ])
    return keyboard

def get_swap_result_keyboard(transaction_id: str) -> InlineKeyboardMarkup:
    """Get swap result keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 تاریخچه", callback_data="view_history"),
            InlineKeyboardButton(text="💱 تبدیل جدید", callback_data="start_swap")
        ],
        [
            InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")
        ]
    ])
    return keyboard