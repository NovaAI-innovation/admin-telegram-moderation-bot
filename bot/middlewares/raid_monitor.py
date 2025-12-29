from typing import Any, Awaitable, Callable, Dict
import time
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update, ChatMemberUpdated
from db.redis_store import redis_client
from bot.utils.constants import (
    REDIS_KEY_RAID_MODE, REDIS_KEY_JOIN_COUNTER,
    RAID_JOIN_THRESHOLD, RAID_WINDOW, RAID_COOLDOWN
)
import logging

logger = logging.getLogger(__name__)

class RaidMonitorMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # We check for new joins in Update
        if isinstance(event, Update) and event.chat_member:
            cm = event.chat_member
            # Check if it's a new member joining
            if cm.new_chat_member.status == "member" and cm.old_chat_member.status in ["left", "kicked"]:
                await self._increment_joins()

        # Inject Raid Mode status into data
        is_raid = await redis_client.get(REDIS_KEY_RAID_MODE)
        data["is_raid_mode"] = bool(is_raid)
        
        return await handler(event, data)

    async def _increment_joins(self):
        now = int(time.time())
        # Sliding window using a sorted set or simple counter with expire
        # For MVP, a simple counter per window is easier
        current_window = now // RAID_WINDOW
        key = f"{REDIS_KEY_JOIN_COUNTER}:{current_window}"
        
        count = await redis_client.incr(key)
        if count == 1:
            await redis_client.expire(key, RAID_WINDOW + 10)
        
        if count >= RAID_JOIN_THRESHOLD:
            await self._trigger_raid_mode(data["bot"])

    async def _trigger_raid_mode(self, bot):
        is_active = await redis_client.get(REDIS_KEY_RAID_MODE)
        if not is_active:
            logger.warning("RAID MODE TRIGGERED!")
            await redis_client.set(REDIS_KEY_RAID_MODE, "1", ex=RAID_COOLDOWN)
            
            # Send alert to owner (FR4)
            from bot.utils.formatting import get_raid_alert_text
            from config.settings import settings
            try:
                await bot.send_message(settings.OWNER_ID, get_raid_alert_text())
            except Exception as e:
                logger.error(f"Failed to send raid alert: {e}")
