"""
KERASEH Swap Bot - Main Entry Point
Telegram bot for TON network cryptocurrency exchange
"""

import asyncio
import logging
import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from bot.handlers import start, help, swap, wallet, balance, history, admin
from bot.middlewares import AuthMiddleware, LoggingMiddleware
from database.connection import init_database, cleanup_database
from services.ton_service import init_ton_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
WEBHOOK_URL = os.getenv('WEBHOOK_URL')
WEBHOOK_PATH = os.getenv('WEBHOOK_PATH', '/webhook')
WEBAPP_URL = os.getenv('WEBAPP_URL', 'https://your-domain.com')
PORT = int(os.getenv('PORT', 8080))

if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")

async def create_bot():
    """Create and configure bot"""
    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Register middlewares
    dp.message.middleware(LoggingMiddleware())
    dp.callback_query.middleware(LoggingMiddleware())
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())
    
    # Register routers
    dp.include_router(start.router)
    dp.include_router(help.router)
    dp.include_router(swap.router)
    dp.include_router(wallet.router)
    dp.include_router(balance.router)
    dp.include_router(history.router)
    dp.include_router(admin.router)
    
    return bot, dp

async def on_startup(bot: Bot):
    """Bot startup handler"""
    logger.info("🚀 Starting KERASEH Swap Bot...")
    
    try:
        # Initialize database
        await init_database()
        logger.info("✅ Database initialized")
        
        # Initialize TON service
        await init_ton_service()
        logger.info("✅ TON service initialized")
        
        # Set bot commands
        from bot.keyboards.commands import get_bot_commands
        commands = await get_bot_commands()
        await bot.set_my_commands(commands)
        logger.info("✅ Bot commands set")
        
        # Set webhook if in production
        if WEBHOOK_URL:
            webhook_url = f"{WEBHOOK_URL}{WEBHOOK_PATH}"
            await bot.set_webhook(webhook_url)
            logger.info(f"✅ Webhook set to {webhook_url}")
        
        logger.info("🎉 Bot started successfully!")
        
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        raise

async def on_shutdown(bot: Bot):
    """Bot shutdown handler"""
    logger.info("🛑 Shutting down bot...")
    
    try:
        # Cleanup database connections
        await cleanup_database()
        logger.info("✅ Database connections closed")
        
        # Remove webhook
        if WEBHOOK_URL:
            await bot.delete_webhook()
            logger.info("✅ Webhook removed")
        
        # Close bot session
        await bot.session.close()
        logger.info("✅ Bot session closed")
        
        logger.info("👋 Bot shutdown complete")
        
    except Exception as e:
        logger.error(f"❌ Error during shutdown: {e}")

async def create_app():
    """Create aiohttp application for webhook"""
    bot, dp = await create_bot()
    
    # Register startup and shutdown handlers
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Create aiohttp app
    app = web.Application()
    
    # Setup webhook handler
    webhook_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=os.getenv('WEBHOOK_SECRET')
    )
    webhook_handler.register(app, path=WEBHOOK_PATH)
    
    # Setup application
    setup_application(app, dp, bot=bot)
    
    return app

async def run_polling():
    """Run bot in polling mode (for development)"""
    bot, dp = await create_bot()
    
    # Register startup and shutdown handlers
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    try:
        logger.info("🔄 Starting bot in polling mode...")
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("⏹️ Polling stopped by user")
    finally:
        await bot.session.close()

async def run_webhook():
    """Run bot with webhook (for production)"""
    app = await create_app()
    
    try:
        logger.info(f"🌐 Starting webhook server on port {PORT}...")
        web.run_app(app, host='0.0.0.0', port=PORT)
    except KeyboardInterrupt:
        logger.info("⏹️ Webhook server stopped by user")

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='KERASEH Swap Bot')
    parser.add_argument('--mode', choices=['polling', 'webhook'], default='polling',
                       help='Bot running mode')
    
    args = parser.parse_args()
    
    if args.mode == 'polling':
        asyncio.run(run_polling())
    else:
        asyncio.run(run_webhook())

if __name__ == '__main__':
    main()