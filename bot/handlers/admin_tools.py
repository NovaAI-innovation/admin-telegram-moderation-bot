from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, ChatPermissions
from aiogram.exceptions import TelegramBadRequest
from bot.utils.formatting import (
    get_admin_action_text, get_warn_text, 
    get_config_menu_text, get_config_keyboard,
    get_appeal_confirmation_text, get_appeal_review_text,
    get_appeal_review_keyboard, get_appeal_final_text
)
from bot.utils.constants import (
    ACTION_BAN, ACTION_MUTE, ACTION_WARN, STATUS_ADMIN,
    REDIS_KEY_ACTIVE_APPEAL, ACTION_APPROVE_APPEAL, ACTION_DENY_APPEAL,
    REDIS_KEY_INFRACTION_CONTEXT
)
from db.redis_store import redis_client
import asyncio
import json
from db.base import SessionLocal
from db.repositories.user_reputation import UserReputationRepository
from db.repositories.group_config import GroupConfigRepository
from db.repositories.audit_log import AuditLogRepository
from config.settings import settings
from bot.services.reputation import reputation_service
import logging

router = Router()
logger = logging.getLogger(__name__)

def is_admin_or_owner(user_id: int, user_status: str) -> bool:
    return user_id == settings.OWNER_ID or user_status == STATUS_ADMIN

@router.callback_query(F.data == "appeal_deletion")
async def on_appeal_click(callback: CallbackQuery, bot: Bot):
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    chat_name = callback.message.chat.title or "Private"

    # 1. Check if already appealed
    key = REDIS_KEY_ACTIVE_APPEAL.format(user_id=user_id)
    if await redis_client.exists(key):
        return await callback.answer("You have already submitted an appeal.", show_alert=True)

    # 2. Try to find recent infraction context in Redis (Story 6.1)
    # We scan for recent keys for this user/chat
    pattern = REDIS_KEY_INFRACTION_CONTEXT.format(chat_id=chat_id, user_id=user_id, timestamp="*")
    keys = await redis_client.keys(pattern)
    
    reason = "Automated Moderation"
    content_preview = "No context available (expired)"
    
    if keys:
        # Get the most recent one
        keys.sort(reverse=True)
        context_raw = await redis_client.get(keys[0])
        if context_raw:
            context = json.loads(context_raw)
            reason = context.get("reason", reason)
            text = context.get("text", "")
            content_preview = (text[:100] + "...") if len(text) > 100 else text

    # 3. Mark as appealed in Redis (7 days TTL)
    await redis_client.set(key, "1", ex=604800)

    # 4. Notify Moderators
    if settings.MOD_ONLY_CHANNEL_ID:
        risk_score = reputation_service.calculate_risk_score(user_id)
        try:
            full_reason = f"{reason}\n<b>Content:</b> <i>{content_preview}</i>"
            await bot.send_message(
                settings.MOD_ONLY_CHANNEL_ID,
                get_appeal_review_text(user_id, callback.from_user.full_name, risk_score, full_reason, chat_name),
                reply_markup=get_appeal_review_keyboard(user_id, chat_id)
            )
        except Exception as e:
            logger.error(f"Failed to send appeal to mod channel: {e}")

    await callback.answer(get_appeal_confirmation_text(), show_alert=True)

@router.callback_query(F.data.startswith("apprv_"))
async def on_appeal_approve(callback: CallbackQuery, bot: Bot, user_status: str = None):
    if not is_admin_or_owner(callback.from_user.id, user_status):
        return await callback.answer("Not authorized.", show_alert=True)

    parts = callback.data.split("_")
    target_user_id = int(parts[1])
    target_chat_id = int(parts[2])

    try:
        # 1. Unban/Unmute
        await bot.unban_chat_member(target_chat_id, target_user_id, only_if_banned=True)
        
        # 2. Reset Reputation (Story 5.3)
        with SessionLocal() as db:
            repo = UserReputationRepository(db)
            rep = repo.get_reputation(target_user_id)
            rep.warnings_count = 0
            rep.risk_score = 0.0
            db.commit()
            
            AuditLogRepository(db).log_action(
                target_user_id, target_chat_id, "appeal_approved", ACTION_APPROVE_APPEAL
            )

        # 3. Update review message
        await callback.message.edit_text(
            callback.message.text + f"\n\n✅ <b>Approved by:</b> {callback.from_user.full_name}"
        )
        
        # 4. Notify in main group
        await bot.send_message(
            target_chat_id,
            f"✅ <b>Appeal Approved!</b> User ID <code>{target_user_id}</code> has been reinstated."
        )

    except Exception as e:
        logger.error(f"Error approving appeal: {e}")
        await callback.answer(f"Error: {e}")

@router.callback_query(F.data.startswith("deny_"))
async def on_appeal_deny(callback: CallbackQuery, bot: Bot, user_status: str = None):
    if not is_admin_or_owner(callback.from_user.id, user_status):
        return await callback.answer("Not authorized.", show_alert=True)

    parts = callback.data.split("_")
    target_user_id = int(parts[1])
    target_chat_id = int(parts[2])

    # 1. Update review message
    await callback.message.edit_text(
        callback.message.text + f"\n\n❌ <b>Denied by:</b> {callback.from_user.full_name}"
    )
    
    # 2. Log action
    with SessionLocal() as db:
        AuditLogRepository(db).log_action(
            target_user_id, target_chat_id, "appeal_denied", ACTION_DENY_APPEAL
        )
    
    await callback.answer("Appeal denied.")

@router.message(Command("ban"))
async def cmd_ban(message: Message, bot: Bot, user_status: str = None):
    if not is_admin_or_owner(message.from_user.id, user_status):
        return

    target_user = None
    if message.reply_to_message:
        target_user = message.reply_to_message.from_user
    
    if not target_user:
        return await message.answer("Please reply to a user to ban them.")

    if target_user.id == settings.OWNER_ID:
        return await message.answer("Cannot ban the Group Owner.")

    try:
        await bot.ban_chat_member(message.chat.id, target_user.id)
        await message.answer(get_admin_action_text("ban", target_user.full_name, message.from_user.full_name))
        
        with SessionLocal() as db:
            AuditLogRepository(db).log_action(target_user.id, message.chat.id, "manual_ban", ACTION_BAN)
    except TelegramBadRequest as e:
        await message.answer(f"Failed to ban: {e.message}")

@router.message(Command("mute"))
async def cmd_mute(message: Message, bot: Bot, user_status: str = None):
    if not is_admin_or_owner(message.from_user.id, user_status):
        return

    target_user = message.reply_to_message.from_user if message.reply_to_message else None
    if not target_user:
        return await message.answer("Please reply to a user to mute them.")

    try:
        await bot.restrict_chat_member(
            message.chat.id, 
            target_user.id, 
            permissions=ChatPermissions(can_send_messages=False)
        )
        await message.answer(get_admin_action_text("mute", target_user.full_name, message.from_user.full_name))
        
        with SessionLocal() as db:
            AuditLogRepository(db).log_action(target_user.id, message.chat.id, "manual_mute", ACTION_MUTE)
    except TelegramBadRequest as e:
        await message.answer(f"Failed to mute: {e.message}")

@router.message(Command("warn"))
async def cmd_warn(message: Message, user_status: str = None):
    if not is_admin_or_owner(message.from_user.id, user_status):
        return

    target_user = message.reply_to_message.from_user if message.reply_to_message else None
    if not target_user:
        return await message.answer("Please reply to a user to warn them.")

    with SessionLocal() as db:
        repo = UserReputationRepository(db)
        warn_count = repo.warn_user(target_user.id)
        AuditLogRepository(db).log_action(target_user.id, message.chat.id, "manual_warn", ACTION_WARN)
        
    await message.answer(get_warn_text(target_user.full_name, warn_count))

@router.message(Command("logs"))
async def cmd_logs(message: Message, user_status: str = None):
    if not is_admin_or_owner(message.from_user.id, user_status):
        return

    with SessionLocal() as db:
        # Simple retrieval of last 10 logs for this chat
        from db.models.audit_log import AuditLog
        logs = db.query(AuditLog).filter(AuditLog.chat_id == message.chat.id).order_by(AuditLog.timestamp.desc()).limit(10).all()
        
    if not logs:
        return await message.answer("No logs found for this chat.")

    response = "<b>📜 Recent Audit Logs:</b>\n\n"
    for log in logs:
        response += f"• {log.timestamp.strftime('%H:%M:%S')} | User {log.user_id} | {log.action_taken} ({log.rule_triggered})\n"
    
    await message.answer(response)

@router.message(Command("config"))
async def cmd_config(message: Message, user_status: str = None):
    if not is_admin_or_owner(message.from_user.id, user_status):
        return

    with SessionLocal() as db:
        config = GroupConfigRepository(db).get_config(message.chat.id)
        
    await message.answer(
        get_config_menu_text(),
        reply_markup=get_config_keyboard(config)
    )

@router.callback_query(F.data.startswith("cfg_toggle_"))
async def on_config_toggle(callback: CallbackQuery, user_status: str = None):
    if not is_admin_or_owner(callback.from_user.id, user_status):
        return await callback.answer("Not authorized.", show_alert=True)

    field_map = {
        "cfg_toggle_link": "link_filter_enabled",
        "cfg_toggle_spam": "spam_filter_enabled",
        "cfg_toggle_captcha": "captcha_enabled",
        "cfg_toggle_raid": "raid_mode_enabled"
    }
    
    field = field_map.get(callback.data)
    if not field:
        return

    with SessionLocal() as db:
        repo = GroupConfigRepository(db)
        config = repo.get_config(callback.message.chat.id)
        current_val = getattr(config, field)
        repo.update_config(callback.message.chat.id, **{field: not current_val})
        new_config = repo.get_config(callback.message.chat.id)

    await callback.message.edit_reply_markup(reply_markup=get_config_keyboard(new_config))
    await callback.answer("Setting updated.")
