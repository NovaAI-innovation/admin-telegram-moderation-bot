---
stepsCompleted: [step-01-init, step-02-context, step-03-starter, step-04-decisions, step-05-patterns, step-06-structure, step-07-validation, step-08-complete]
inputDocuments: ["_bmad-output/planning-artifacts/prd.md", "_bmad-output/planning-artifacts/research/technical-telegram-moderation-bot-research-2025-12-29.md"]
workflowType: 'architecture'
project_name: 'admin'
user_name: 'casey'
date: '2025-12-29'
documentCounts:
  prdCount: 1
  uxCount: 0
  researchCount: 1
  projectDocsCount: 0
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**
The system must act as a real-time automated moderator. Key architectural capabilities include proactive join-phase shielding, multi-pillar content filtering (Regex, Link, Sentiment), and a robust human-in-the-loop appeal system. This implies a modular "Moderation Engine" that can execute multiple checks in parallel.

**Non-Functional Requirements:**
Performance is the primary driver: **< 300ms end-to-end latency** and **20 msg/sec throughput**. Security requirements mandate **Zero-Trust webhook validation** and **7-day data TTL**. Reliability targets **99.9% uptime** with forced graceful degradation if external reputation APIs (CAS/SpamWatch) fail.

**Scale & Complexity:**
This is a High-complexity backend project. It involves real-time event streaming, distributed state (Reputation), and high-frequency I/O with the Telegram API.

- Primary domain: api_backend
- Complexity level: High
- Estimated architectural components: 5 (Webhook Listener, Message Queue, Moderation Worker Pool, Data Store, Action Executor)

### Technical Constraints & Dependencies
*   **Telegram Bot API Limits:** 30 messages/second outbound limit.
*   **PII Liability:** Strict 7-day retention policy for message content.
*   **External API Latency:** CAS/SpamWatch lookups must be cached to prevent bottlenecking the 300ms target.

### Cross-Cutting Concerns Identified
*   **Audit Logging:** Every autonomous action must be traceable for the appeal process.
*   **Rate-Limit Management:** Distributed throttling to avoid Telegram 429 errors during raids.
*   **Admin Identity:** Ensuring bot commands only respond to verified, immutable admin IDs.

## Starter Template Evaluation

### Primary Technology Domain

api_backend based on project requirements analysis

### Starter Options Considered

1. **Aiogram v3 Production Boilerplate:** High-performance async framework with SQLAlchemy 2.0 and Redis. Focuses on raw speed and concurrency.
2. **PTB v20 Production Template:** Official, mature Python wrapper. Robust but slightly higher overhead than Aiogram.

### Selected Starter: Aiogram v3 Production Boilerplate

**Rationale for Selection:**
Aiogram v3 is optimized for the `asyncio` event loop, making it the best fit for handling high-frequency message streams and raids while maintaining our 300ms latency target.

**Initialization Command:**

```bash
pip install aiogram sqlalchemy alembic redis pydantic-settings
```

**Architectural Decisions Provided by Starter:**

**Language & Runtime:**
Python 3.11+ using the `asyncio` event loop for non-blocking I/O.

**Data Layer:**
Hybrid approach: PostgreSQL (Persistence) + Redis (Volatile State/FSM).

**Build Tooling:**
Docker & Docker Compose for orchestrated, reproducible environments.

**Testing Framework:**
`pytest` with `pytest-asyncio` for comprehensive handler testing.

**Code Organization:**
Modular, middleware-centric structure to keep moderation pillars decoupled.

**Development Experience:**
Strong typing with Pydantic and modular handler registration.

**Note:** Project initialization using this command should be the first implementation story.

## Core Architectural Decisions

### Decision Priority Analysis

**Critical Decisions (Block Implementation):**
*   **Data Retention:** Redis-only storage for message content with a 7-day `EXPIRE` TTL.
*   **Security:** Double-layered validation (Secret Token + Immutable Owner Guard).
*   **Moderation Flow:** Asynchronous Redis Queue architecture (Webhook ➔ Queue ➔ Worker).

**Important Decisions (Shape Architecture):**
*   **Hosting:** Containerized VPS (Docker Compose) for constant readiness and zero "cold starts."
*   **Database:** PostgreSQL for persistent Reputation and Audit logs.

**Deferred Decisions (Post-MVP):**
*   **External Dashboard:** Postponed until the "Growth" phase.
*   **AI Model Selection:** Basic sentiment analysis for the MVP; advanced LLMs deferred to Phase 2.

### Data Architecture
*   **PostgreSQL (v16):** Persistent store for User Reputation Scores and administrative Audit Logs.
*   **Redis (v7):** Volatile store for message content (7-day TTL), rate-limiting counters, and the asynchronous task queue.

### Authentication & Security
*   **Zero-Trust Inbound:** AIogram middleware validates the `X-Telegram-Bot-Api-Secret-Token` header on every request.
*   **Immutable Admin Guard:** A hardcoded list of IDs in `config.py` that overrides all mutable group settings.

### API & Communication Patterns
*   **Asynchronous Processing:** Using `aiogram`'s native async capabilities coupled with a Redis task queue to decouple I/O from moderation logic.
*   **Webhook Protocol:** Primary communication via HTTPS Webhooks for production efficiency.

### Infrastructure & Deployment
*   **Docker Compose:** Orchestrates three services: `bot-engine`, `postgres-db`, and `redis-cache`.
*   **Monitoring:** Sentry for error tracking; Prometheus metrics for monitoring moderation latency.

### Decision Impact Analysis

**Implementation Sequence:**
1. Environment Setup: Docker Compose with Secret Token configuration.
2. Webhook Listener: Implementing the async queue push.
3. Moderation Worker: Implementing the "Safety" and "Anti-Scam" pillars.
4. Data Purge: Verifying Redis `EXPIRE` logic for 7-day TTL.

**Cross-Component Dependencies:**
The Moderation Worker is the most complex component, as it depends on both the Redis Queue for intake and the PostgreSQL database for reputation checks.

## Implementation Patterns & Consistency Rules

### Pattern Categories Defined
**Critical Conflict Points Identified:** 5 key areas where AI agents must follow strict conventions to ensure compatibility across the Five Pillars.

### Naming Patterns
**Database Naming Conventions:**
*   Tables: Plural `snake_case` (e.g., `user_reputations`, `audit_logs`).
*   Columns: `snake_case` (e.g., `is_whitelisted`, `joined_at`).
*   Foreign Keys: `{table_singular}_id`.

**API & Data Naming:**
*   JSON Fields: Strict `snake_case` to maintain parity with the Telegram Bot API.
*   Endpoints: Plural nouns, `snake_case` (e.g., `/api/v1/user_reputations`).

**Code Naming Conventions:**
*   Classes: `PascalCase`.
*   Functions/Variables: `snake_case` (PEP 8 standard).
*   Constants: `UPPER_SNAKE_CASE` (e.g., `OWNER_ID_WHITELIST`).

### Structure Patterns
**Project Organization:**
*   Feature-Based Handlers: Code is organized by moderation pillar (e.g., `bot/handlers/anti_scam.py`, `bot/handlers/respect.py`).
*   Service Layer: Core moderation logic lives in `bot/services/` and is independent of the Aiogram types.
*   Database Access: Repository pattern used in `db/repositories/` to isolate SQLAlchemy logic.

**File Structure Patterns:**
*   Tests: Located in a top-level `tests/` directory mirroring the `bot/` structure.
*   Config: Centralized in `config/settings.py` using `pydantic-settings`.

### Format Patterns
**API Response Formats:**
*   Standard Wrapper: `{ "status": "success/error", "data": {...}, "error": { "code": "...", "message": "..." } }`.
*   Date Format: ISO 8601 strings (UTC).

### Communication Patterns
**Event System Patterns (Redis Queue):**
*   Event Naming: `pillar.action` format (e.g., `safety.delete_msg`, `reputation.update_score`).
*   Async Patterns: All I/O operations must use `await`. No blocking `time.sleep()` allowed.

### Process Patterns
**Error Handling Patterns:**
*   Middleware Catch-all: A global Aiogram middleware catches unhandled exceptions and reports them to Sentry.
*   Graceful Recovery: If Redis is unavailable, the bot must log the error and attempt to process messages synchronously as a fail-safe.

## Project Structure & Boundaries

### Complete Project Directory Structure

```
admin/
├── .github/
│   └── workflows/
│       └── ci-cd.yml          # GitHub Actions for Docker deploy
├── bot/
│   ├── __main__.py            # Entry point (Polling or Webhook startup)
│   ├── handlers/              # Pillar-specific interaction logic
│   │   ├── anti_scam.py       # Link filtering & Domain blacklists
│   │   ├── anti_spam.py       # Regex & Velocity checks
│   │   ├── gatekeeping.py     # Welcomes, CAPTCHA, & Restrictions
│   │   ├── respect.py         # Sentiment & Misconduct monitoring
│   │   └── admin_tools.py     # Manual commands & Appeal handling
│   ├── middlewares/           # Cross-cutting logic
│   │   ├── auth.py            # Secret Token & Immutable Owner Guard
│   │   ├── raid_monitor.py    # Global velocity detection (Raid Mode)
│   │   └── sentry.py          # Error reporting
│   ├── services/              # Core business logic (Hexagon)
│   │   ├── moderation.py      # Main decision engine
│   │   ├── reputation.py      # Score calculation logic
│   │   └── queue_worker.py    # Redis task consumer
│   └── utils/
│       ├── constants.py       # Hardcoded Owner IDs & Defaults
│       └── formatting.py      # Tombstone message templates
├── config/
│   └── settings.py            # Pydantic Settings (ENV based)
├── db/
│   ├── base.py                # SQLAlchemy Base
│   ├── models/                # Reputation & Audit Log tables
│   ├── repositories/          # Data access layer (Postgres)
│   └── redis_store.py         # Redis logic (TTL Content & Cache)
├── migrations/                # Alembic migration files
├── tests/
│   ├── conftest.py            # Pytest fixtures (Mocks)
│   ├── handlers/              # Integration tests for pillars
│   └── services/              # Unit tests for moderation logic
├── docker-compose.yml         # Bot + Postgres + Redis
├── Dockerfile                 # Multi-stage production build
├── alembic.ini
└── requirements.txt
```

### Architectural Boundaries

**API Boundaries:**
*   External: All interaction with Telegram goes through the `bot/handlers/` layer. No service or repository may call the Telegram API directly.
*   Internal: The `bot/services/` layer is the "Brain." Handlers convert Telegram objects into plain Python data for the services.

**Service Boundaries:**
*   Each moderation pillar in `handlers/` communicates only with the `moderation.py` service.
*   The `queue_worker.py` is the only component that should trigger the `Action Executor` (deleting messages).

**Data Boundaries:**
*   Postgres: Only for permanent reputation and logs. No message text allowed.
*   Redis: All message content and volatile state. Mandatory 7-day `EXPIRE`.

### Requirements to Structure Mapping

**Feature/Epic Mapping:**
*   Threat Mitigation (FR1-5): `handlers/anti_scam.py`, `handlers/anti_spam.py`.
*   Member Gatekeeping (FR6-9): `handlers/gatekeeping.py`.
*   Admin Controls (FR10-13): `handlers/admin_tools.py`.
*   Accountability & Appeals (FR14-16): `handlers/admin_tools.py` + `db/models/`.
*   Data Privacy (FR17-19): `db/redis_store.py` + `middlewares/auth.py`.

### Integration Points

**Internal Communication:**
*   Intake: `Webhook` ➔ `Middleware` (Validate) ➔ `Handler` ➔ `Redis Queue`.
*   Processing: `Queue` ➔ `Worker` ➔ `Moderation Service` ➔ `Action` (Telegram API).

**External Integrations:**
*   Reputation APIs: `services/reputation.py` calls CAS/SpamWatch with local Redis caching.

## Architecture Validation Results

### Coherence Validation ✅
*   **Decision Compatibility:** The combination of Aiogram v3 (async) and a Redis Queue ensures the bot never blocks, which is essential for the 300ms latency target. The choice of Redis-only storage for message content solves the 7-day TTL requirement natively.
*   **Pattern Consistency:** Our strict adherence to PEP 8 and the Repository Pattern ensures that the data layer remains isolated from the moderation logic.
*   **Structure Alignment:** The feature-based project structure correctly separates the Five Pillars, allowing for parallel development and testing.

### Requirements Coverage Validation ✅
*   **Functional Requirements Coverage:** Every FR, from Anti-Scam (FR1) to the Appeal System (FR14-16), has a designated home in the `bot/handlers/` or `bot/services/` directories.
*   **Non-Functional Requirements Coverage:** The architecture explicitly addresses latency (Redis Queue), security (Secret Token Middleware), and privacy (7-day Redis EXPIRE).

### Implementation Readiness Validation ✅
*   **Decision Completeness:** All critical tech versions (Python 3.11+, Postgres 16, Redis 7) are locked in.
*   **Structure Completeness:** The project tree is fully defined, from the CI/CD pipeline to the unit test fixtures.
*   **Pattern Completeness:** Naming conventions and event formats are clearly established to prevent agent conflicts.

### Architecture Completeness Checklist
*   [x] Requirements Analysis Complete
*   [x] Architectural Decisions Finalized
*   [x] Implementation Patterns Defined
*   [x] Project Structure Mapped

### Architecture Readiness Assessment
**Overall Status:** READY FOR IMPLEMENTATION
**Confidence Level:** HIGH
**Key Strengths:** Proactive join-phase shielding and zero-latency asynchronous pipeline.

### Implementation Handoff

**AI Agent Guidelines:**
*   Follow all architectural decisions exactly as documented.
*   Use implementation patterns consistently across all components.
*   Respect project structure and boundaries.
*   Refer to this document for all architectural questions.

**First Implementation Priority:**
Initialize the project structure and Docker environment using:
```bash
pip install aiogram sqlalchemy alembic redis pydantic-settings
```
