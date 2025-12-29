from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update, Message
from config.settings import settings
import logging

logger = logging.getLogger(__name__)

class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # Secret Token validation for Webhooks is typically handled at the request level,
        # but we can check if it's passed in the data if we've populated it there.
        # For now, we'll focus on the Owner Fail-safe as per Story 1.1 Task 4.
        
        user = data.get("event_from_user")
        if user and user.id == settings.OWNER_ID:
            # Bypass all checks for the owner
            data["is_owner"] = True
            return await handler(event, data)
        
        data["is_owner"] = False
        return await handler(event, data)

class SecretTokenMiddleware(BaseMiddleware):
    """
    Note: In a real-world scenario with aiogram webhooks, 
    the secret token is usually validated by the WebhookHandler.
    This is a placeholder to demonstrate where it would sit in the flow.
    """
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # In a real webhook setup, the header is checked before this.
        # If we were to check it here, we'd need access to the request headers.
        return await handler(event, data)
