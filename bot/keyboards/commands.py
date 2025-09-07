"""
Bot commands configuration for KERASEH Swap Bot
"""

from aiogram.types import BotCommand
from database.connection import get_bot_commands

async def get_bot_commands():
    """Get bot commands from database or return default commands"""
    try:
        # Try to get commands from database
        commands_data = await get_bot_commands()
        
        if commands_data:
            commands = []
            for cmd_data in commands_data:
                commands.append(BotCommand(
                    command=cmd_data['command'],
                    description=cmd_data['description']
                ))
            return commands
    except Exception:
        pass
    
    # Return default commands if database is not available
    return [
        BotCommand(command="start", description="شروع و خوشامدگویی"),
        BotCommand(command="help", description="راهنمای استفاده"),
        BotCommand(command="swap", description="شروع فرآیند تبدیل ارز"),
        BotCommand(command="wallet", description="مدیریت کیف‌پول"),
        BotCommand(command="balance", description="مشاهده موجودی"),
        BotCommand(command="history", description="تاریخچه تراکنش‌ها"),
        BotCommand(command="admin", description="پنل ادمین (فقط برای ادمین‌ها)")
    ]