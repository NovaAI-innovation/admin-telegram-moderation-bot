import asyncio
from aiogram import Router, F, Bot
from aiogram.types import ChatMemberUpdated, CallbackQuery, ChatPermissions
from db.redis_store import redis_client
from bot.utils.constants import (
    REDIS_KEY_USER_STATUS, STATUS_NEW, STATUS_VETTED,
    REDIS_KEY_PENDING_CAPTCHA, CAPTCHA_TIMEOUT, PROBATION_PERIOD
)
from bot.utils.formatting import (
    get_captcha_text, get_captcha_keyboard, get_welcome_text
)
from bot.services.reputation import reputation_service
import logging

router = Router()
logger = logging.getLogger(__name__)

@router.chat_member()
async def on_user_join(event: ChatMemberUpdated, bot: Bot):
    # Check if it's a new member joining
    if event.new_chat_member.status == "member" and event.old_chat_member.status in ["left", "kicked"]:
        user = event.new_chat_member.user
        chat_id = event.chat.id
        
        logger.info(f"User {user.id} joined chat {chat_id}")

        # 0. Global Reputation Check (Story 4.3)
        is_scammer = await reputation_service.check_external_reputation(user.id)
        if is_scammer:
            logger.warning(f"Global Scammer detected: {user.id}. Banning immediately.")
            try:
                await bot.ban_chat_member(chat_id, user.id)
                return # Stop processing join
            except Exception as e:
                logger.error(f"Failed to ban global scammer: {e}")
        
        # 1. Restrict user
        try:
            await bot.restrict_chat_member(
                chat_id=chat_id,
                user_id=user.id,
                permissions=ChatPermissions(can_send_messages=False)
            )
            
            # 2. Send CAPTCHA
            msg = await bot.send_message(
                chat_id=chat_id,
                text=get_captcha_text(user.full_name),
                reply_markup=get_captcha_keyboard()
            )
            
            # 3. Store pending captcha
            key = REDIS_KEY_PENDING_CAPTCHA.format(chat_id=chat_id, user_id=user.id)
            await redis_client.set(key, str(msg.message_id), ex=CAPTCHA_TIMEOUT)
            
            # 4. Schedule timeout check
            asyncio.create_task(handle_captcha_timeout(bot, chat_id, user.id, msg.message_id))
            
        except Exception as e:
            logger.error(f"Error handling join for {user.id}: {e}")

async def handle_captcha_timeout(bot: Bot, chat_id: int, user_id: int, message_id: int):
    await asyncio.sleep(CAPTCHA_TIMEOUT)
    key = REDIS_KEY_PENDING_CAPTCHA.format(chat_id=chat_id, user_id=user_id)
    if await redis_client.exists(key):
        logger.info(f"CAPTCHA timeout for user {user_id}")
        try:
            await bot.kick_chat_member(chat_id, user_id)
            await bot.unban_chat_member(chat_id, user_id) # Unban so they can try again later
            await bot.delete_message(chat_id, message_id)
            await redis_client.delete(key)
        except Exception as e:
            logger.error(f"Error kicking user {user_id} after timeout: {e}")

@router.callback_query(F.data == "captcha_verify")
async def on_captcha_verify(callback: CallbackQuery, bot: Bot):
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    key = REDIS_KEY_PENDING_CAPTCHA.format(chat_id=chat_id, user_id=user_id)
    
    if await redis_client.exists(key):
        logger.info(f"User {user_id} passed CAPTCHA")
        
        # 1. Unrestrict
        await bot.restrict_chat_member(
            chat_id=chat_id,
            user_id=user_id,
            permissions=ChatPermissions(
                can_send_messages=True,
                can_send_audios=True,
                can_send_documents=True,
                can_send_photos=True,
                can_send_videos=True,
                can_send_video_notes=True,
                can_send_voice_notes=True,
                can_send_polls=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
                can_change_info=False,
                can_invite_users=True,
                can_pin_messages=False
            )
        )
        
        # 2. Set Status to NEW with Probation
        status_key = REDIS_KEY_USER_STATUS.format(user_id=user_id)
        await redis_client.set(status_key, STATUS_NEW, ex=PROBATION_PERIOD)
        
        # 3. Cleanup CAPTCHA message
        await callback.message.delete()
        await redis_client.delete(key)
        
        # 4. Welcome Message
        await bot.send_message(
            chat_id=chat_id,
            text=get_welcome_text(callback.from_user.full_name)
        )
        
        await callback.answer("Verified! Welcome to the group.")
    else:
        await callback.answer("This challenge is no longer valid.", show_alert=True)
