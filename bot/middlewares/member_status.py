from typing import Any, Awaitable, Callable, Dict, List
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User, Update
from config.settings import settings
from db.redis_store import redis_client
from bot.utils.constants import (
    STATUS_NEW, STATUS_VETTED, STATUS_ADMIN, 
    REDIS_KEY_USER_STATUS
)
import logging

logger = logging.getLogger(__name__)

class MemberStatusMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user: User = data.get("event_from_user")
        if not user or user.is_bot:
            return await handler(event, data)

        # 1. Immutable Owner Guard (FR11)
        if user.id == settings.OWNER_ID:
            data["user_status"] = STATUS_ADMIN
            return await handler(event, data)

        # 2. Check Redis for cached status
        key = REDIS_KEY_USER_STATUS.format(user_id=user.id)
        status = await redis_client.get(key)

        if not status:
            # 3. Check if user is Admin in the chat (FR8)
            # This is slightly heavy, so we should cache the result
            if isinstance(event, Update) and (event.message or event.callback_query):
                chat = (event.message.chat if event.message else event.callback_query.message.chat)
                
                if chat.type in ["group", "supergroup"]:
                    try:
                        admins = await chat.get_administrators()
                        if any(admin.user.id == user.id for admin in admins):
                            status = STATUS_ADMIN
                            # Cache admin status for 1 hour
                            await redis_client.set(key, STATUS_ADMIN, ex=3600)
                        else:
                            # Default to VETTED if they've been here, 
                            # but for safety let's say VETTED if not NEW.
                            # In a real app, Story 2.4 Task 3 would handle promotion.
                            status = STATUS_VETTED
                    except Exception as e:
                        logger.error(f"Error checking admin status: {e}")
                        status = STATUS_VETTED
                else:
                    status = STATUS_VETTED
            else:
                status = STATUS_VETTED
        
        data["user_status"] = status
        return await handler(event, data)
