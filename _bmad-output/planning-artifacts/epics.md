---
stepsCompleted: [step-01-validate-prerequisites, step-02-design-epics, step-03-create-stories, step-04-final-validation]
inputDocuments: ["_bmad-output/planning-artifacts/prd.md", "_bmad-output/planning-artifacts/architecture.md", "_bmad-output/planning-artifacts/research/technical-telegram-moderation-bot-research-2025-12-29.md"]
---

# admin - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for admin, decomposing the requirements from the PRD, UX Design if it exists, and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

FR1: System can detect and delete messages containing blacklisted link patterns in real-time.
FR2: System can detect and delete messages matching configured Regex spam patterns.
FR3: System can identify coordinated "Spam Raids" based on message velocity and source account age.
FR4: System can automatically enter "Raid Mode" (global group mute) when a threat threshold is exceeded.
FR5: System can leave a "Tombstone" message explaining why a post was deleted.
FR6: System can greet new members with customizable group rules and welcome messages.
FR7: System can apply temporary restrictions (e.g., "Mute" or "No Links") to new members for a configurable duration.
FR8: System can distinguish between "New Members," "Vetted Members," and "Whitelisted Admins."
FR9: System can enforce a join-phase challenge (e.g., CAPTCHA) to prevent automated bot entries.
FR10: Admins can manually Ban, Mute, or Warn users via bot commands.
FR11: System can provide a hardcoded fail-safe to prevent the bot from acting against the Group Owner or authorized Admins.
FR12: System can expose a log of all autonomous actions for administrative audit.
FR13: Admins can configure bot sensitivity levels and specific rule toggles (e.g., enable/disable Link Filter).
FR14: Banned or restricted users can initiate an automated "Appeal" request.
FR15: Admins can review, approve, or deny appeals through a private moderation channel.
FR16: System can automatically reverse bot actions (unban/unmute) upon admin approval of an appeal.
FR17: System can automatically purge message content logs and user-identifiable data after a 7-day TTL.
FR18: System can maintain long-term user "Reputation Scores" without storing actual message history.
FR19: System can verify the authenticity of incoming Telegram updates via secret token validation.

### NonFunctional Requirements

NFR1: End-to-end processing time for automated moderation must be < 300ms for 95% of events.
NFR2: System must handle sustained throughput of 20 messages per second per bot instance.
NFR3: Command responses must be acknowledged and executed within 500ms.
NFR4: Mandatory validation of X-Telegram-Bot-Api-Secret-Token header.
NFR5: Secrets managed via environment variables; never hardcoded or logged.
NFR6: Admin status verified against hardcoded "Immutable Owner ID".
NFR7: Target availability of 99.9%.
NFR8: Graceful degradation to local rules if external APIs fail.
NFR9: Worker architecture must support horizontal scaling.
NFR10: External reputation lookups must complete in < 150ms.
NFR11: External API results cached locally for 60 minutes.

### Additional Requirements

- **Starter Template**: Aiogram v3 Production Boilerplate (Requires: `pip install aiogram sqlalchemy alembic redis pydantic-settings`). This is the first implementation priority for Epic 1 Story 1.
- **Language & Runtime**: Python 3.11+ using the `asyncio` event loop.
- **Data Architecture**: PostgreSQL (v16) for persistence (Reputation/Logs) and Redis (v7) for volatile store (7-day TTL, rate-limiting, task queue).
- **Moderation Flow**: Asynchronous Redis Queue architecture (Webhook ➔ Queue ➔ Worker).
- **Hosting**: Containerized VPS (Docker Compose) with services for `bot-engine`, `postgres-db`, and `redis-cache`.
- **Monitoring**: Sentry for error tracking and Prometheus for latency metrics.
- **Project Structure**: Organized by moderation pillar (anti_scam, anti_spam, gatekeeping, respect, admin_tools).
- **Naming Patterns**: Strict `snake_case` for DB, JSON, and PEP 8 for code.

### FR Coverage Map

- FR1: Epic 1 - Anti-Scam Shield
- FR2: Epic 1 - Anti-Spam Engine
- FR3: Epic 2 - Raid Identification
- FR4: Epic 2 - Raid Mode Trigger
- FR5: Epic 1 - Deletion Tombstones
- FR6: Epic 2 - New Member Greeting
- FR7: Epic 2 - New Member Restrictions
- FR8: Epic 2 - Member Status Logic
- FR9: Epic 2 - Join Challenge (CAPTCHA)
- FR10: Epic 3 - Manual Admin Commands
- FR11: Epic 1 - Admin Fail-safe
- FR12: Epic 3 - Action Logs
- FR13: Epic 3 - Bot Configuration
- FR14: Epic 5 - User Appeal Path
- FR15: Epic 5 - Admin Appeal Review
- FR16: Epic 5 - Automated Appeal Reversal
- FR17: Epic 6 - Data Lifecycle Purge
- FR18: Epic 4 - Reputation System
- FR19: Epic 1 - Secret Token Validation

## Epic List

### Epic 1: High-Performance Foundation & Core Shield
Establish the zero-latency async architecture and the absolute must-have "Anti-Scam" and "Anti-Spam" pillars. At the end of this epic, the bot is live and deleting known scam links in < 300ms.
**FRs covered:** FR1, FR2, FR5, FR11, FR19.

### Epic 2: Intelligent Gatekeeping & Raid Defense
Protect the community's front door. Admins can rest easy knowing bot-farms are challenged at the gate and mass raids are automatically throttled.
**FRs covered:** FR3, FR4, FR6, FR7, FR8, FR9.

### Epic 3: Admin Command Center & Auditability
Empower admins with manual tools and a complete audit trail. The bot becomes a transparent partner, logging every action for Sarah's review.
**FRs covered:** FR10, FR12, FR13.

### Epic 4: Social Harmony (Respect) & Reputation
Beyond technical threats, the bot begins to monitor the "Social" health of the group using sentiment analysis and long-term reputation scores.
**FRs covered:** FR18 + Respect Pillar.

### Epic 5: Frictionless Appeals & Accountability
Ensure the system is "Human-in-the-loop" and fair. Banned users can appeal, and admins can reverse bot decisions with a single click.
**FRs covered:** FR14, FR15, FR16.

### Epic 6: Privacy Shield & Lifecycle Management
Automate the "Ghost Policy." All PII and message content is purged after 7 days, ensuring total GDPR and privacy compliance.
**FRs covered:** FR17.

## Epic 1: High-Performance Foundation & Core Shield

Establish the zero-latency async architecture and the absolute must-have "Anti-Scam" and "Anti-Spam" pillars.

### Story 1.1: Project Scaffolding & Zero-Trust Middleware
As a Lead Developer,
I want to initialize the Aiogram v3 boilerplate with Secret Token validation,
So that we have a secure, Dockerized foundation for the bot engine.

**Acceptance Criteria:**
**Given** a clean development environment
**When** I run the initialization command and configure Docker Compose
**Then** the bot should successfully start and return a 200 OK only to webhooks containing the correct X-Telegram-Bot-Api-Secret-Token
**And** the Group Owner ID should be hardcoded in the config as a fail-safe whitelist.

### Story 1.2: Asynchronous Message Ingestion (The Queue)
As an Architect,
I want to implement a Redis-backed message queue,
So that the bot can ingest high-frequency updates without blocking the Telegram webhook.

**Acceptance Criteria:**
**Given** an incoming message update
**When** the middleware receives the event
**Then** the message payload should be pushed to a Redis queue and a 200 OK should be returned to Telegram in < 50ms
**And** a separate queue_worker.py should be able to pop the message for processing.

### Story 1.3: The Anti-Scam Shield (Link Filtering)
As an Admin (Sarah),
I want the bot to instantly delete known malicious links,
So that my members are protected from "drainers" and phishing.

**Acceptance Criteria:**
**Given** a message containing a URL
**When** the URL matches our link blacklist or is a known "shortener" pattern
**Then** the bot should delete the message in < 300ms
**And** it should post a "Tombstone" message explaining the deletion (FR5).

### Story 1.4: High-Speed Anti-Spam Engine (Regex)
As an Admin (Sarah),
I want to configure Regex patterns to catch repetitive spam,
So that the group chat remains clean of bot-generated clutter.

**Acceptance Criteria:**
**Given** a message matching a configured Regex pattern
**When** the bot processes the message
**Then** the message should be deleted instantly
**And** the action should be logged to the Audit Log service.

## Epic 2: Intelligent Gatekeeping & Raid Defense

Protect the community's front door. Admins can rest easy knowing bot-farms are challenged at the gate and mass raids are automatically throttled.

### Story 2.1: Join Challenge (CAPTCHA)
As a Group Member (Alex),
I want to be greeted by a simple interaction challenge when I join,
So that the group stays safe from automated bot entries.

**Acceptance Criteria:**
**Given** a new member joins the group
**When** the join event is detected
**Then** the bot should restrict the user's ability to post and present a one-click CAPTCHA button
**And** it should automatically unrestrict them once the challenge is passed (FR9).

### Story 2.2: New Member Probation & Welcome
As a Group Member (Alex),
I want to receive clear group rules and follow a "probation" period,
So that I understand the community standards while being prevented from posting links immediately.

**Acceptance Criteria:**
**Given** a new member successfully joins
**When** they attempt to post a link within their first 5 minutes
**Then** the bot should delete the message and gently remind them of the "vetted member" policy
**And** it should display the group rules as part of the welcome message (FR6, FR7).

### Story 2.3: Raid Detection & "Raid Mode" Trigger
As an Admin (Sarah),
I want the bot to automatically enter "Raid Mode" during a mass attack,
So that my group is protected even when I'm offline.

**Acceptance Criteria:**
**Given** a burst of 10+ new joins within 1 minute (FR3)
**When** the threshold is exceeded
**Then** the bot should trigger "Raid Mode" (FR4), muting all new members and disabling link posting group-wide
**And** it should notify the admins in the audit channel.

### Story 2.4: Member Status Persistence (New vs. Vetted)
As a Service Architect,
I want to track the "Probation" status of every member in Redis,
So that the bot can accurately distinguish between new risks and trusted chatters.

**Acceptance Criteria:**
**Given** a user ID
**When** they send a message
**Then** the bot should check their status (NEW, VETTED, ADMIN) in < 50ms using the Redis cache
**And** it should update their status to VETTED once their probation timer expires (FR8).

## Epic 3: Admin Command Center & Auditability

Empower admins with manual tools and a complete audit trail.

### Story 3.1: Core Admin Commands (Ban/Mute/Warn)
As an Admin (Sarah),
I want simple /ban, /mute, and /warn commands,
So that I can manually handle any misconduct the bot misses.

**Acceptance Criteria:**
**Given** an admin issues a command (e.g., /ban @username)
**When** the bot validates the admin's identity (FR11)
**Then** it should execute the action via the Telegram API in < 500ms
**And** it should confirm the action with a public message.

### Story 3.2: Automated Action Logs (Audit Trail)
As an Admin (Sarah),
I want a permanent record of every automated deletion and ban,
So that I can review the bot's decisions and ensure accuracy.

**Acceptance Criteria:**
**Given** an automated moderation event occurs
**When** the bot completes the action
**Then** it should save a JSON log entry to the PostgreSQL database including user_id, reason, action, and timestamp (FR12)
**And** it should maintain a 7-day TTL for the raw message content while keeping the metadata permanent.

### Story 3.3: Dynamic Bot Configuration
As an Admin (Sarah),
I want to toggle specific rules and adjust sensitivity,
So that the bot's behavior fits my group's unique needs.

**Acceptance Criteria:**
**Given** a /config command
**When** Sarah changes a setting (e.g., link_filter=OFF)
**Then** the bot should update the group configuration in PostgreSQL
**And** the changes should take effect immediately across all worker nodes (FR13).

## Epic 4: Social Harmony (Respect) & Reputation

Monitor the "Social" health of the group using sentiment analysis and long-term reputation scores.

### Story 4.1: The Respect Pillar (Sentiment Monitoring)
As an Admin (Sarah),
I want the bot to flag aggressive or disrespectful language,
So that the community remains civil and welcoming.

**Acceptance Criteria:**
**Given** a message from a member
**When** the sentiment analysis service flags it as "High Aggression" or "Hate Speech"
**Then** the bot should send a private warning to the user and log the event
**And** it should suggest a cooldown (mute) if the behavior repeats.

### Story 4.2: User Reputation Scores
As a Service Architect,
I want to track long-term behavior scores for every user,
So that the bot can be more lenient with trusted members and stricter with "risky" ones.

**Acceptance Criteria:**
**Given** a user sends a message
**When** the bot processes the event
**Then** it should update the user's risk_score in PostgreSQL based on their history
**And** it should never store actual message text in this record, only the aggregated score (FR18).

### Story 4.3: External Reputation Integration (CAS/SpamWatch)
As an Admin (Sarah),
I want the bot to leverage global blacklists,
So that known scammers are banned before they even post once.

**Acceptance Criteria:**
**Given** a new join event
**When** the reputation service checks the user's ID against CAS or SpamWatch APIs
**Then** the result should be cached in Redis for 60 minutes (NFR11)
**And** if the user is a "known scammer," they should be auto-banned immediately.

## Epic 5: Frictionless Appeals & Accountability

Ensure the system is "Human-in-the-loop" and fair.

### Story 5.1: The Appeal Path (User Interface)
As a Banned User,
I want a clear way to appeal an automated ban,
So that I can be reinstated if the bot made a mistake.

**Acceptance Criteria:**
**Given** a user is banned by the bot
**When** the bot posts the "Tombstone" message
**Then** the message should include an "Appeal" button
**And** clicking the button should send a request to the admin private channel (FR14).

### Story 5.2: Admin Appeal Review (Private Channel)
As an Admin (Sarah),
I want a private channel where I can review appeals,
So that I can approve or deny them without cluttering the main group.

**Acceptance Criteria:**
**Given** a new appeal is submitted
**When** the bot routes it to the mod_only channel
**Then** it should show the user's reputation score and the reason for the ban
**And** it should provide "Approve" and "Deny" buttons (FR15).

### Story 5.3: Automated Action Reversal
As an Admin (Sarah),
I want the bot to automatically handle the unbanning once I approve an appeal,
So that I don't have to manually manage group settings.

**Acceptance Criteria:**
**Given** an admin clicks "Approve" on an appeal
**When** the bot receives the callback
**Then** it immediately unbans the user and notifies them in the group (FR16)
**And** it should reset the user's risk_score to a neutral baseline.

## Epic 6: Privacy Shield & Lifecycle Management

Automate the "Ghost Policy" and data lifecycle.

### Story 6.1: Automated 7-Day Message Purge
As a Privacy Advocate,
I want the bot to automatically delete old message logs and hashes,
So that no long-term PII record is kept.

**Acceptance Criteria:**
**Given** a message is stored in the Redis cache
**When** the 7-day EXPIRE timer is reached
**Then** Redis should automatically delete the key
**And** no record of the actual message text should exist anywhere in the system (FR17).

### Story 6.2: Permanent Reputation vs. Volatile Content
As a Database Administrator,
I want to ensure that SQL logs only contain non-identifiable metadata,
So that our long-term audit trail is privacy-compliant.

**Acceptance Criteria:**
**Given** an audit log entry is created in PostgreSQL
**When** the entry is saved
**Then** it should only contain user_id, rule_triggered, and action_taken
**And** the actual message content should never be moved from Redis to Postgres.
