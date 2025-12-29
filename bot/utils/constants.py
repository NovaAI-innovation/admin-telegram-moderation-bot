# Redis Queue Constants
QUEUE_NAME = "admin:moderation:queue"

# Event Types
EVENT_INCOMING = "safety.incoming"
EVENT_LINK_CHECK = "safety.link_check"
EVENT_SPAM_CHECK = "safety.spam_check"

# Moderation Action Constants
ACTION_DELETE = "delete"
ACTION_BAN = "ban"
ACTION_MUTE = "mute"
ACTION_WARN = "warn"

# TTL Constants
MESSAGE_CONTENT_TTL = 604800  # 7 days in seconds
PROBATION_PERIOD = 300       # 5 minutes in seconds
CAPTCHA_TIMEOUT = 120        # 2 minutes in seconds

# Raid Mode Thresholds
RAID_JOIN_THRESHOLD = 10     # 10 joins
RAID_WINDOW = 60             # per 60 seconds
RAID_COOLDOWN = 300          # 5 minutes

# Member Statuses
STATUS_NEW = "NEW"
STATUS_VETTED = "VETTED"
STATUS_ADMIN = "ADMIN"

# Redis Keys
REDIS_KEY_USER_STATUS = "user:{user_id}:status"
REDIS_KEY_RAID_MODE = "admin:raid_mode"
REDIS_KEY_JOIN_COUNTER = "admin:joins:window"
REDIS_KEY_PENDING_CAPTCHA = "captcha:{chat_id}:{user_id}"
REDIS_KEY_ACTIVE_APPEAL = "active_appeal:{user_id}"
REDIS_KEY_INFRACTION_CONTEXT = "infraction:{chat_id}:{user_id}:{timestamp}"

# Actions
ACTION_APPROVE_APPEAL = "approve_appeal"
ACTION_DENY_APPEAL = "deny_appeal"
