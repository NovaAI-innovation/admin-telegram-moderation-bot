# Epic 4: Social Harmony (Respect) & Reputation - Completed

## Implementation Summary

### Story 4.1: The Respect Pillar (Sentiment Monitoring)
- **Aggression Check:** Implemented `check_aggression` in `bot/services/moderation.py` using localized regex patterns for common insults and harassment.
- **Respect Handler:** Created `bot/handlers/respect.py` to monitor and flag disrespectful language.
- **Escalation:** Implemented a warning threshold (3 warnings) that triggers an automatic 30-minute "Cooldown Mute."
- **Privacy:** Warnings are delivered privately to the user where possible, and message content is deleted without being stored in SQL.

### Story 4.2: User Reputation Scores
- **Risk Calculation:** `ReputationService.calculate_risk_score` implemented to factor in historical warnings.
- **Persistence:** Warnings and risk metadata are persisted in the `user_reputations` table in PostgreSQL.
- **Zero-Leaked PII:** Confirmed that the database only stores aggregated scores and warning counts, never the message history.

### Story 4.3: External Reputation Integration (CAS/SpamWatch)
- **API Clients:** Implemented async HTTP clients for CAS (Combot Anti-Spam) and SpamWatch APIs with a strict 150ms timeout.
- **Caching:** External lookup results are cached in Redis for 60 minutes to ensure high performance.
- **Auto-Ban:** Integrated external reputation checks into the join-phase (`bot/handlers/gatekeeping.py`). Known scammers are banned immediately upon entry.

## Key Components
- `bot/handlers/respect.py`
- `bot/services/reputation.py`
- Updated `bot/handlers/gatekeeping.py` (Join-phase external lookup)
- Updated `bot/services/moderation.py` (Aggression detection)
