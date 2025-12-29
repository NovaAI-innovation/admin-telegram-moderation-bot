from aiogram import Router, F, Bot
from aiogram.types import Message, ChatPermissions
from bot.services.moderation import moderation_service
from db.base import SessionLocal
from db.repositories.user_reputation import UserReputationRepository
from db.repositories.audit_log import AuditLogRepository
from bot.utils.constants import ACTION_MUTE, STATUS_ADMIN, REDIS_KEY_INFRACTION_CONTEXT, MESSAGE_CONTENT_TTL
from db.redis_store import redis_client
import logging
import asyncio
import time
import json

router = Router()
logger = logging.getLogger(__name__)

# Configurable limits
AGGRESSION_WARN_LIMIT = 3
COOLDOWN_MUTE_DURATION = 1800 # 30 minutes

@router.message(F.text | F.caption)
async def handle_respect(message: Message, bot: Bot, user_status: str = None):
    # Ignore admins
    if user_status == STATUS_ADMIN:
        return

    text = message.text or message.caption
    rule_triggered = moderation_service.check_aggression(text)
    
    if rule_triggered:
        user_id = message.from_user.id
        chat_id = message.chat.id
        timestamp = int(time.time())
        
        logger.info(f"Aggression detected from {user_id}: {rule_triggered}")
        
        try:
            # Story 6.1: Store volatile context in Redis with 7-day TTL
            context_key = REDIS_KEY_INFRACTION_CONTEXT.format(
                chat_id=chat_id, user_id=user_id, timestamp=timestamp
            )
            context_data = {
                "reason": f"Aggression: {rule_triggered}",
                "text": text
            }
            await redis_client.set(context_key, json.dumps(context_data), ex=MESSAGE_CONTENT_TTL)

            # 1. Log to DB and increment warnings
            with SessionLocal() as db:
                repo = UserReputationRepository(db)
                warn_count = repo.warn_user(user_id)
                AuditLogRepository(db).log_action(
                    user_id=user_id,
                    chat_id=chat_id,
                    rule=f"aggression: {rule_triggered}",
                    action="warn"
                )
            
            # 2. Check for escalation
            if warn_count >= AGGRESSION_WARN_LIMIT:
                await bot.restrict_chat_member(
                    chat_id,
                    user_id,
                    permissions=ChatPermissions(can_send_messages=False),
                    until_date=int(asyncio.get_event_loop().time() + COOLDOWN_MUTE_DURATION)
                )
                await message.answer(
                    f"🔇 <b>{message.from_user.full_name}</b> has been muted for 30 minutes "
                    f"due to repeated disrespectful behavior."
                )
            else:
                # Send private warning if possible, otherwise public
                try:
                    await bot.send_message(
                        user_id,
                        f"⚠️ <b>Warning:</b> Your language in the group was flagged as aggressive.\n"
                        f"Please remain respectful. Warning {warn_count}/{AGGRESSION_WARN_LIMIT}."
                    )
                    await message.delete()
                except Exception:
                    # Fallback to public message if user has bot blocked
                    sent = await message.reply(
                        f"⚠️ <b>{message.from_user.full_name}</b>, please remain respectful. "
                        f"Message deleted."
                    )
                    await message.delete()
                    await asyncio.sleep(5)
                    await sent.delete()
                    
        except Exception as e:
            logger.error(f"Error in respect pillar: {e}")
