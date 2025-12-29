from aiogram import Router, F
from aiogram.types import Message
from bot.utils.link_parser import extract_links
from bot.services.moderation import moderation_service
from bot.utils.formatting import get_tombstone_text, get_appeal_keyboard
from bot.utils.constants import STATUS_NEW, REDIS_KEY_INFRACTION_CONTEXT, MESSAGE_CONTENT_TTL
from db.redis_store import redis_client
import logging
import asyncio
import time
import json

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text | F.caption)
async def handle_links(message: Message, user_status: str = None):
    # 1. Check Probation (Story 2.2)
    is_new = user_status == STATUS_NEW
    
    links = extract_links(message)
    if not links:
        return
    
    # If user is NEW, they are not allowed to post ANY links
    should_delete = is_new
    reason = "Probation: No Links Allowed" if is_new else "Malicious Link Detected"
    
    if not should_delete:
        for link in links:
            if moderation_service.is_blacklisted_link(link):
                should_delete = True
                break
    
    if should_delete:
        user_id = message.from_user.id
        chat_id = message.chat.id
        timestamp = int(time.time())
        
        logger.info(f"Deleting message from {user_id} (Status: {user_status}). Reason: {reason}")
        try:
            # Story 6.1: Store volatile context in Redis with 7-day TTL
            context_key = REDIS_KEY_INFRACTION_CONTEXT.format(
                chat_id=chat_id, user_id=user_id, timestamp=timestamp
            )
            context_data = {
                "reason": reason,
                "text": message.text or message.caption,
                "links": links
            }
            await redis_client.set(context_key, json.dumps(context_data), ex=MESSAGE_CONTENT_TTL)

            await message.delete()
            # Send tombstone
            sent_msg = await message.answer(
                get_tombstone_text(reason=reason),
                reply_markup=get_appeal_keyboard()
            )
            
            # If it was a probation deletion, auto-delete tombstone after 10s (AC 3)
            if is_new:
                await asyncio.sleep(10)
                await sent_msg.delete()
                
        except Exception as e:
            logger.error(f"Failed to delete message: {e}")
