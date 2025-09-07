"""
Authentication middleware for KERASEH Swap Bot
"""

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
import logging

from database.connection import get_user_by_telegram_id, create_user

logger = logging.getLogger(__name__)

class AuthMiddleware(BaseMiddleware):
    """Middleware for user authentication and registration"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        """Process authentication for each message/callback"""
        
        # Get user info
        if isinstance(event, Message):
            user = event.from_user
        else:
            user = event.from_user
        
        if not user:
            return await handler(event, data)
        
        user_id = user.id
        username = user.username
        first_name = user.first_name
        last_name = user.last_name
        
        # Check if user exists in database
        db_user = await get_user_by_telegram_id(user_id)
        
        if not db_user:
            # Create new user
            try:
                await create_user(
                    telegram_id=user_id,
                    username=username,
                    first_name=first_name,
                    last_name=last_name
                )
                logger.info(f"New user created: {user_id} ({username})")
            except Exception as e:
                logger.error(f"Failed to create user {user_id}: {e}")
        
        # Add user data to context
        data['user'] = db_user or {
            'id': user_id,
            'telegram_id': user_id,
            'username': username,
            'first_name': first_name,
            'last_name': last_name,
            'status': 'active'
        }
        
        return await handler(event, data)