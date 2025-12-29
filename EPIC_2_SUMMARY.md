# Epic 2: Intelligent Gatekeeping & Raid Defense - Completed

## Implementation Summary

### Story 2.1: Join Challenge (CAPTCHA)
- **Gatekeeping:** `bot/handlers/gatekeeping.py` handles `ChatMemberUpdated` events.
- **Restriction:** New members are restricted (can't send messages) upon joining.
- **Challenge:** One-click CAPTCHA presented with a 2-minute timeout.
- **Cleanup:** Failed challenges result in a kick (unbanned for retry).

### Story 2.2: New Member Probation & Welcome
- **Welcome:** Passes CAPTCHA triggers a rules-based welcome message.
- **Probation:** `STATUS_NEW` assigned for 5 minutes (via Redis TTL).
- **Filtering:** `bot/handlers/anti_scam.py` updated to delete ANY links from users with `STATUS_NEW`.

### Story 2.3: Raid Detection & "Raid Mode" Trigger
- **Monitor:** `bot/middlewares/raid_monitor.py` tracks join velocity using a sliding window.
- **Trigger:** 10+ joins in 60s activates "Raid Mode" (global toggle in Redis).
- **Alert:** Owner receives a "Raid Alert" notification.

### Story 2.4: Member Status Persistence (New vs. Vetted)
- **Middleware:** `bot/middlewares/member_status.py` resolves user status (`ADMIN`, `VETTED`, `NEW`).
- **Persistence:** Status is cached in Redis for high-speed lookup.
- **Transition:** Probation automatically expires after 5 minutes, transitioning users from `NEW` to `VETTED` (default status).

## Key Components
- `bot/middlewares/member_status.py`
- `bot/middlewares/raid_monitor.py`
- `bot/handlers/gatekeeping.py`
- Updated `bot/handlers/anti_scam.py` with probation logic.
