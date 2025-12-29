from aiogram import Router, F
from aiogram.types import Message
from bot.services.moderation import moderation_service
from bot.utils.formatting import get_tombstone_text, get_appeal_keyboard
from db.base import SessionLocal
from db.repositories.audit_log import AuditLogRepository
from bot.utils.constants import ACTION_DELETE, REDIS_KEY_INFRACTION_CONTEXT, MESSAGE_CONTENT_TTL
from db.redis_store import redis_client
import logging
import time
import json

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text | F.caption)
async def handle_spam(message: Message):
    text = message.text or message.caption
    rule_triggered = moderation_service.check_spam(text)
    
    if rule_triggered:
        user_id = message.from_user.id
        chat_id = message.chat.id
        timestamp = int(time.time())
        
        logger.info(f"Spam detected (Rule: {rule_triggered}) from user {user_id}")
        try:
            # Story 6.1: Store volatile context in Redis with 7-day TTL
            context_key = REDIS_KEY_INFRACTION_CONTEXT.format(
                chat_id=chat_id, user_id=user_id, timestamp=timestamp
            )
            context_data = {
                "reason": f"Spam Pattern: {rule_triggered}",
                "text": text
            }
            await redis_client.set(context_key, json.dumps(context_data), ex=MESSAGE_CONTENT_TTL)

            # 1. Delete message
            await message.delete()
            
            # 2. Log to Audit Trail
            with SessionLocal() as db:
                repo = AuditLogRepository(db)
                repo.log_action(
                    user_id=user_id,
                    chat_id=chat_id,
                    rule=f"spam_regex: {rule_triggered}",
                    action=ACTION_DELETE
                )
            
            # 3. Send Tombstone
            await message.answer(
                get_tombstone_text(reason="Spam Pattern Detected"),
                reply_markup=get_appeal_keyboard()
            )
        except Exception as e:
            logger.error(f"Failed to handle spam: {e}")
