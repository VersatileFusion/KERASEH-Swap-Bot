"""
Wallet menu keyboards for KERASEH Swap Bot
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List, Dict, Any

def get_wallet_menu_keyboard(wallets: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Get wallet management menu keyboard"""
    buttons = []
    
    # Add wallet buttons
    for wallet in wallets:
        wallet_id = wallet['id']
        address = wallet['wallet_address']
        is_primary = wallet['is_primary']
        
        # Truncate address for display
        display_address = f"{address[:10]}...{address[-10:]}"
        if is_primary:
            display_address += " (اصلی)"
        
        buttons.append([
            InlineKeyboardButton(text=display_address, callback_data=f"wallet_info_{wallet_id}")
        ])
    
    # Add action buttons
    buttons.extend([
        [
            InlineKeyboardButton(text="🔗 اتصال کیف‌پول جدید", callback_data="connect_wallet")
        ],
        [
            InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")
        ]
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_wallet_connection_keyboard() -> InlineKeyboardMarkup:
    """Get wallet connection keyboard"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔗 اتصال کیف‌پول", callback_data="connect_wallet")
        ],
        [
            InlineKeyboardButton(text="🏠 منوی اصلی", callback_data="main_menu")
        ]
    ])
    return keyboard

def get_wallet_actions_keyboard(wallet_id: int, is_primary: bool) -> InlineKeyboardMarkup:
    """Get wallet actions keyboard"""
    buttons = []
    
    if not is_primary:
        buttons.append([
            InlineKeyboardButton(text="⭐ تنظیم به عنوان اصلی", callback_data=f"set_primary_{wallet_id}")
        ])
    
    buttons.append([
        InlineKeyboardButton(text="❌ قطع اتصال", callback_data=f"disconnect_wallet_{wallet_id}")
    ])
    
    buttons.append([
        InlineKeyboardButton(text="🔙 بازگشت", callback_data="wallet_menu")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)