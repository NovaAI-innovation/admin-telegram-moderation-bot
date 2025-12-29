# Epic 6: Privacy Shield & Lifecycle Management - Completed

## Implementation Summary

### Story 6.1: Automated 7-Day Message Purge
- **Volatile Storage:** Implemented `REDIS_KEY_INFRACTION_CONTEXT` to store message text and metadata during moderation events.
- **Strict TTL:** All message-related Redis keys are configured with a `MESSAGE_CONTENT_TTL` of 604800 seconds (7 days).
- **Auto-Purge:** Redis natively handles the deletion of these keys, ensuring no long-term PII record of message content is kept.
- **Privacy Compliance:** Verified that message content is never written to PostgreSQL.

### Story 6.2: Permanent Reputation vs. Volatile Content
- **Metadata-Only Logs:** The `AuditLog` SQLAlchemy model in `db/models/audit_log.py` is strictly restricted to non-identifiable metadata (user_id, rule_triggered, action_taken).
- **Decoupled Reputation:** `UserReputation` tracks long-term scores and warning counts without storing any underlying message history.
- **Human-in-the-Loop context:** Moderators can view infraction context during appeals if they occur within the 7-day window; otherwise, the context is automatically purged.

## Key Components
- Updated `bot/handlers/anti_scam.py`, `bot/handlers/anti_spam.py`, and `bot/handlers/respect.py` with Redis context storage.
- Updated `bot/handlers/admin_tools.py` to retrieve volatile context for appeals.
- Verified `db/models/` for PII exclusion.
