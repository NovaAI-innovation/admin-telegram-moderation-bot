from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup

def get_tombstone_text(reason: str) -> str:
    return (
        f"<b>⚠️ Message Deleted</b>\n\n"
        f"<b>Reason:</b> {reason}\n"
        f"<i>Our community is protected against scams and spam. "
        f"If you believe this was a mistake, you can appeal below.</i>"
    )

def get_appeal_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    # Appeal logic is in Epic 5, but we add the button placeholder
    builder.button(text="📩 Appeal Deletion", callback_data="appeal_deletion")
    return builder.as_markup()

def get_captcha_text(user_name: str) -> str:
    return (
        f"<b>Welcome, {user_name}!</b> 👋\n\n"
        f"To protect our group from bots, please click the button below within 2 minutes "
        f"to verify you are human."
    )

def get_captcha_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ I am Human", callback_data="captcha_verify")
    return builder.as_markup()

def get_welcome_text(user_name: str) -> str:
    return (
        f"<b>Welcome to the group, {user_name}!</b> 🎉\n\n"
        f"<b>📜 Group Rules:</b>\n"
        f"1. Be respectful to others.\n"
        f"2. No spam or malicious links.\n"
        f"3. No unsolicited advertising.\n\n"
        f"<i>Note: You are in a 5-minute probation period. "
        f"Posting links is currently restricted.</i>"
    )

def get_raid_alert_text() -> str:
    return (
        f"<b>🚨 RAID ALERT!</b>\n\n"
        f"High join velocity detected. <b>Raid Mode</b> has been activated.\n"
        f"Standard gatekeeping is intensified."
    )

def get_admin_action_text(action: str, user_name: str, admin_name: str, reason: str = None) -> str:
    emoji = {"ban": "🚫", "mute": "🔇", "warn": "⚠️"}.get(action, "⚡")
    text = f"{emoji} <b>{user_name}</b> has been <b>{action}ed</b> by Admin <b>{admin_name}</b>."
    if reason:
        text += f"\n<b>Reason:</b> {reason}"
    return text

def get_warn_text(user_name: str, warn_count: int) -> str:
    return (
        f"⚠️ <b>{user_name}</b>, you have been warned.\n"
        f"<b>Current Warnings:</b> {warn_count}"
    )

def get_config_menu_text() -> str:
    return "<b>⚙️ Bot Configuration</b>\n\nToggle features and adjust sensitivity below:"

def get_config_keyboard(config) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    def toggle_icon(val): return "✅ ON" if val else "❌ OFF"
    
    builder.button(text=f"Link Filter: {toggle_icon(config.link_filter_enabled)}", callback_data="cfg_toggle_link")
    builder.button(text=f"Spam Filter: {toggle_icon(config.spam_filter_enabled)}", callback_data="cfg_toggle_spam")
    builder.button(text=f"CAPTCHA: {toggle_icon(config.captcha_enabled)}", callback_data="cfg_toggle_captcha")
    builder.button(text=f"Raid Mode: {toggle_icon(config.raid_mode_enabled)}", callback_data="cfg_toggle_raid")
    
    builder.adjust(2)
    return builder.as_markup()

def get_appeal_review_text(user_id: int, user_name: str, risk_score: float, reason: str, chat_name: str) -> str:
    return (
        f"<b>📥 New Appeal Submitted</b>\n\n"
        f"👤 <b>User:</b> {user_name} (ID: <code>{user_id}</code>)\n"
        f"🏠 <b>Chat:</b> {chat_name}\n"
        f"📉 <b>Risk Score:</b> {risk_score:.1f}\n"
        f"❓ <b>Original Reason:</b> {reason}\n"
        f"📅 <b>Date:</b> ISO 8601 Timestamp\n\n"
        f"Please review and take action below:"
    )

def get_appeal_review_keyboard(user_id: int, chat_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Approve (Unban)", callback_data=f"apprv_{user_id}_{chat_id}")
    builder.button(text="❌ Deny (Stay Banned)", callback_data=f"deny_{user_id}_{chat_id}")
    builder.adjust(2)
    return builder.as_markup()

def get_appeal_confirmation_text() -> str:
    return "✅ Your appeal has been sent to the moderators for review. Please wait."

def get_appeal_final_text() -> str:
    return "❌ This decision is final and cannot be appealed again."
