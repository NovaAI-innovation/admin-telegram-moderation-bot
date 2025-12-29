# Epic 5: Frictionless Appeals & Accountability - Completed

## Implementation Summary

### Story 5.1: The Appeal Path (User Interface)
- **User Facing UI:** Added an "Appeal" button to the automated deletion "Tombstone" messages.
- **State Management:** Uses Redis to track active appeals per user, preventing multiple simultaneous submissions.
- **Confirmation:** Users receive immediate feedback when their appeal is submitted.

### Story 5.2: Admin Appeal Review (Private Channel)
- **Moderator Routing:** Appeals are routed to a dedicated `MOD_ONLY_CHANNEL_ID` for private review.
- **Rich Context:** Notifications include user ID, risk score, original reason, and chat information.
- **Decision Interface:** Inline buttons for "Approve" (Unban) and "Deny" (Stay Banned).
- **Audit Signature:** The review message updates to show which admin made the decision.

### Story 5.3: Automated Action Reversal
- **Unban Logic:** Approving an appeal automatically unbans/unmutes the user in the target group.
- **Reputation Reset:** Successfully approved appeals reset the user's warning count and risk score to zero.
- **Main Group Notification:** The community is notified when a user has been reinstated.
- **Audit Logging:** Every appeal decision is logged in the PostgreSQL audit trail.

## Key Components
- `bot/handlers/admin_tools.py` (Appeal & Review handlers)
- `bot/utils/formatting.py` (Appeal UI templates)
- `config/settings.py` (MOD_ONLY_CHANNEL_ID configuration)
- `bot/utils/constants.py` (Appeal-related Redis keys)
