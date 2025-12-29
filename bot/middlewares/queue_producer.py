from typing import Any, Awaitable, Callable, Dict
import json
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update
from db.redis_store import redis_client
from bot.utils.constants import QUEUE_NAME, EVENT_INCOMING
import logging

logger = logging.getLogger(__name__)

class QueueProducerMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # We only want to queue Updates
        if isinstance(event, Update):
            try:
                # Push the raw update to Redis
                update_dict = event.model_dump()
                payload = {
                    "event": EVENT_INCOMING,
                    "data": update_dict
                }
                await redis_client.rpush(QUEUE_NAME, json.dumps(payload))
                logger.debug(f"Queued update {event.update_id}")
            except Exception as e:
                logger.error(f"Failed to queue update: {e}")
        
        return await handler(event, data)
