"""
Logging middleware for KERASEH Swap Bot
"""

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
import logging
import time

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseMiddleware):
    """Middleware for logging user interactions"""
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        """Log user interactions"""
        
        start_time = time.time()
        
        # Get user info
        if isinstance(event, Message):
            user = event.from_user
            event_type = "message"
            event_data = {
                "text": event.text,
                "message_id": event.message_id
            }
        else:
            user = event.from_user
            event_type = "callback"
            event_data = {
                "data": event.data,
                "message_id": event.message.message_id
            }
        
        user_id = user.id if user else "unknown"
        username = user.username if user else "unknown"
        
        # Log the event
        logger.info(
            f"User {user_id} ({username}) sent {event_type}: {event_data}"
        )
        
        try:
            # Process the event
            result = await handler(event, data)
            
            # Log success
            duration = time.time() - start_time
            logger.info(
                f"Event processed successfully for user {user_id} in {duration:.2f}s"
            )
            
            return result
            
        except Exception as e:
            # Log error
            duration = time.time() - start_time
            logger.error(
                f"Error processing event for user {user_id} after {duration:.2f}s: {e}"
            )
            raise