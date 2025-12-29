---
stepsCompleted: [step-01-init, step-02-discovery, step-03-success, step-04-journeys, step-05-domain, step-06-innovation, step-07-project-type, step-08-scoping, step-09-functional, step-10-nonfunctional, step-11-complete]
inputDocuments: ["_bmad-output/planning-artifacts/research/technical-telegram-moderation-bot-research-2025-12-29.md"]
workflowType: 'prd'
lastStep: 11
documentCounts:
  briefCount: 0
  researchCount: 1
  brainstormingCount: 0
  projectDocsCount: 0
---

# Product Requirements Document - admin

**Author:** casey
**Date:** 2025-12-29

## Executive Summary

The **admin** project is an automated Telegram moderation bot designed to reclaim community safety and order from the pervasive threats of scammers, spam, and interpersonal misconduct. By providing near-instantaneous response times and a high effectiveness rate, the bot significantly reduces the manual burden on human administrators, allowing communities of all sizes—from large public groups to intimate social chats—to thrive without constant supervision.

### What Makes This Special

While many moderation bots exist, **admin** differentiates itself through a "zero-tolerance" approach to speed and accuracy. It aims to eliminate the "latency gap" where members are exposed to harm before a moderator can act. Its unique value lies in the seamless integration of five core pillars (Safety, Respect, Anti-Scam, Anti-Spam, and Member Moderation), providing a holistic shield that handles both technical threats (drainers, bots) and social friction (misconduct) with equal precision.

## Project Classification

**Technical Type:** api_backend
**Domain:** security/moderation
**Complexity:** High
**Project Context:** Greenfield - new project

The project requires high-performance asynchronous event handling to process message streams in real-time. Given the "High" complexity classification, the architecture will focus on resilient event-driven patterns to ensure the bot remains functional even during high-velocity "raid" attacks.

## Success Criteria

### User Success
Success for the administrator is defined by a "Quiet Group" experience. The primary indicator is a 90% reduction in manual moderation actions. Success is achieved when an admin can leave a group unattended for extended periods, confident that the bot will neutralize 99.9% of technical threats (scams/spam) before they are seen by members.

### Business Success
For the **admin** project, business success is measured by reliability and reputation rather than raw user count in the early stages.
*   **Adoption:** 5-10 high-activity "Anchor" communities successfully protected within 6 months.
*   **Retention:** 100% of "Anchor" groups remain active with the bot, indicating "Set and Forget" trust.
*   **Safety:** Zero instances of "Admin/Owner" false-positive bans.

### Technical Success
*   **Latency:** Message filtering processed in < 300ms.
*   **Availability:** 99.9% uptime (Moderation never sleeps).
*   **Resilience:** Ability to handle "Spam Raids" (10+ messages/second) without service degradation.

### Measurable Outcomes
*   **Effectiveness Rate:** > 99% of known scam links deleted before being viewed.
*   **Admin Time Saved:** Average daily time spent on manual moderation reduced from hours to minutes.

## Product Scope

### MVP - Minimum Viable Product
*   **Core Pillars:** Anti-Spam (Regex/Blacklists) and Anti-Scam (Link Filtering).
*   **Member Gatekeeping:** Automated welcome/rules and "new member" restrictions (e.g., CAPTCHA or time-lock on links).
*   **Essential Commands:** Manual Ban/Mute/Warn for admins.

### Growth Features (Post-MVP)
*   **Respect Pillar:** Automated sentiment analysis to flag/handle verbal misconduct and harassment.
*   **Reputation System:** Cross-group tracking of user behavior (Safe vs. Suspicious).
*   **External Integrations:** Live syncing with CAS and SpamWatch databases.

### Vision (Future)
*   **Predictive Shield:** AI pattern recognition to identify bot-farms during the "join" phase before they post.
*   **Global Blocklist:** A decentralized, real-time shared database of verified scammers across all **admin** bot instances.

## User Journeys

**Journey 1: Sarah (The Admin) - Reclaiming Her Peace of Mind**
Sarah manages a high-traffic community of 5,000 members. She’s exhausted; her "rising action" usually involves waking up at 3 AM to find her group overrun by "Airdrop" scams. She decides to install **admin**. The breakthrough comes during a weekend dinner. While Sarah is away from her phone, a coordinated bot-farm attempts a "raid," joining with 20 accounts and flooding the chat with phishing links. Instead of her phone blowing up with alerts from panicked members, **admin**’s event-driven engine detects the spike. It instantly applies "New Member Restrictions" and deletes every scam link in under 300ms. Sarah checks her logs the next morning. She sees a "Battle Report": 20 bots banned, 45 links removed, 0 members affected. She realizes she hasn't had to delete a single message manually in 24 hours.

**Journey 2: Alex (The Member) - The Shielded Experience**
Alex is a newcomer to the group. He’s excited to learn but wary of the "crypto-drainer" stories he's heard. He joins the chat and is greeted by **admin** with a clear set of community rules and a friendly welcome. An hour later, a scammer—pretending to be an expert—replies to Alex's question with a link to a "helpful tool." Before Alex can even process the message, it vanishes. In its place, a small note from **admin** appears: *"Potential malicious link removed for your safety. Please stick to official links."* Alex feels a wave of relief; he knows this community is a safe haven.

**Journey 3: The Adversary ("Z") - The Wall of Resistance**
"Z" is a bot farmer running a script to spread "drainer" links across 100 groups. He targets Sarah's group, thinking it's easy prey. His bots join, but they are immediately tagged with a "New Member" status by **admin**. When his script triggers the first batch of messages, the bot’s high-speed Regex and Link-Filter flag them instantly. Z tries to vary the text using different characters, but **admin**’s "Respect" pillar detects the pattern of misconduct and applies a global group mute for new members. Z's script hits a wall. Realizing the effectiveness rate is too high to be profitable, he moves his bots to a less-protected group.

### Journey Requirements Summary
These journeys reveal we need the following capabilities:
*   **Onboarding:** Bot installation and group rule broadcasting.
*   **Anti-Raid Logic:** Detecting high-velocity joins and applying temporary global restrictions.
*   **Real-time Filtering:** Deleting messages based on Link-Blacklists and Regex patterns.
*   **Member Status Tracking:** Distinguishing between "New Members" (higher risk) and "Vetted Members."
*   **Admin Dashboard/Logs:** A "Battle Report" or action log for admins to audit the bot's autonomous decisions.
*   **Respect Pillar:** Basic sentiment/pattern analysis to catch users attempting to bypass filters.

## Domain-Specific Requirements

### Security & Moderation Compliance Overview
The **admin** bot operates in a high-adversarial environment where the primary constraints are speed, accuracy, and resilience against social engineering. It must balance aggressive automated defense with ethical transparency to maintain community trust.

### Key Domain Concerns
*   **False Positive Mitigation:** Automated actions must be reversible by human oversight.
*   **Data Minimization:** Privacy is maintained through automated purging of non-essential data.
*   **Hardened Permissions:** The bot must be "immune" to attacks that attempt to turn its power against group leaders.

### Compliance Requirements
*   **GDPR/Privacy:** Implementation of a 7-day TTL (Time-to-Live) on all message content logs.
*   **Telegram ToS:** The bot strictly adheres to official Bot API usage, avoiding "scraping" or unauthorized user-account simulation.
*   **Transparency:** Every automated ban/mute must include a reason and a link to the appeal process.

### Industry Standards & Best Practices
*   **Zero-Trust Event Processing:** Every incoming webhook is validated for authenticity before the moderation engine processes the payload.
*   **Rate-Limit Awareness:** The system explicitly monitors Telegram’s 429 "Retry-After" headers to ensure it doesn't lose connectivity during high-volume raids.

### Required Expertise & Validation
*   **Moderation Engine Validation:** Automated tests using "Scam Link" datasets to verify effectiveness without live group exposure.
*   **Security Audit:** Periodic review of the "Admin Identity" logic to prevent unauthorized escalation of privileges.

### Implementation Considerations
*   **Appeal Workflow:** Requires a dedicated "Mod-Only" channel for reviewing bot-flagged appeals.
*   **Database Cleanup:** Automated cron-jobs for purging PII every 7 days.

## Innovation & Novel Patterns

### Detected Innovation Areas
*   **Proactive Join-Phase Shielding:** Unlike traditional bots that wait for a "bad" message to act, **admin** uses AI pattern recognition during the "Join" phase to identify bot-farm signatures before they ever post.
*   **Zero-Latency Event-Driven Engine:** Implementing an asynchronous message queue architecture (Webhook ➔ Queue ➔ Worker) specifically for Telegram, ensuring a sub-300ms "Time to Moderation" even during high-velocity coordinated raids.
*   **Decentralized Intelligence Sharing:** The **Global Blocklist** serves as a real-time, cross-community reputation network, where a scammer identified in one group is neutralized across all **admin** protected groups simultaneously.

### Market Context & Competitive Landscape
The current market is dominated by reactive, regex-based bots (e.g., Rose, Combot). While effective for simple spam, they fail against modern "drainer" scripts that use character obfuscation and high-speed account rotation. **admin** shifts the paradigm from *content-filtering* to *intent-detection*.

### Validation Approach
*   **Dataset Stress-Testing:** Validating the moderation engine against historical "Scam Raid" logs to measure effectiveness without live user risk.
*   **Latency Benchmarking:** Measuring the performance of the event-driven queue under simulated loads of 20+ messages per second.

### Risk Mitigation
*   **The Appeal Safety Valve:** To mitigate the risk of aggressive AI "over-filtering," a transparent, one-click human appeal process is integrated into every automated action.
*   **Immutable Admin Protection:** Hardcoded logic ensures that the bot's autonomous power can never be used against the community's authorized leaders.

## api_backend Specific Requirements

### Project-Type Overview
The **admin** bot operates as a high-concurrency API backend designed to interface with the Telegram Bot API via Webhooks. Its primary function is to serve as a real-time event processor that ingests message streams, applies complex moderation logic, and executes administrative actions with sub-300ms latency.

### Technical Architecture Considerations
*   **Event-Driven Pipeline:** Every incoming update is pushed to a Redis-backed queue. This ensures the Webhook listener can return a `200 OK` to Telegram immediately, preventing connection timeouts during high-velocity raids.
*   **Priority Action Queue:** Outbound actions are categorized. "Critical Moderation" (Deletions/Bans) takes priority over "Social Tasks" (Welcome messages/Logs) to ensure safety is never delayed by rate-limiting.

### Endpoint Specifications
*   **`/webhook/telegram`:** Primary entry point for real-time message updates.
*   **`/api/v1/reputation/{user_id}`:** REST endpoint for querying or updating the Global Blocklist reputation score.
*   **`/api/v1/config`:** Protected endpoint for remote group configuration (managed via an external dashboard in the Growth phase).

### Authentication & Security Model
*   **Telegram Inbound:** Verification of the `X-Telegram-Bot-Api-Secret-Token` header to ensure updates originate from Telegram.
*   **Internal/Dashboard API:** JWT-based authentication for administrative endpoints.
*   **Data Integrity:** HMAC signatures for reputation data shared between decentralized **admin** instances.

### Data Schemas & Formats
*   **Message Payload:** Standard Telegram JSON updates.
*   **Reputation Record:** Structured JSON containing `user_id`, `risk_score`, `flags` (spam, scam, misconduct), and `last_seen_timestamp`.
*   **Audit Logs:** Append-only JSON records with a 7-day automated purge policy (TTL).

### Rate Limits & Throttling
*   **Outbound Throttle:** Strict compliance with Telegram’s 30 messages/second limit using a Token Bucket algorithm.
*   **Internal Safeguard:** If the queue exceeds a specific threshold (e.g., 500 pending actions), the bot enters "Raid Mode," temporarily muting all new members globally to protect the system and the group.

### Implementation Considerations
*   **Semantic Versioning:** The moderation engine uses semver to ensure that updates to the "Respect" logic can be tested in staging before deployment to live communities.
*   **Mock-Driven CI:** All API endpoints must pass unit tests using mocked Telegram responses to guarantee logic reliability.

## Project Scoping & Phased Development

### MVP Strategy & Philosophy
**MVP Approach:** Problem-Solving MVP. We are ruthlessly focused on solving the "Spam/Scam Raid" problem with maximum speed and reliability.
**Resource Requirements:** Requires a lead developer with expertise in asynchronous Python/Node.js, Redis, and the Telegram Bot API.

### MVP Feature Set (Phase 1)
**Core User Journeys Supported:** Sarah (The Admin) - Reclaiming Her Peace of Mind; Alex (The Member) - The Shielded Experience.

**Must-Have Capabilities:**
*   **Zero-Latency Webhook Pipeline:** Event-driven message ingestion (Webhook ➔ Redis Queue ➔ Worker).
*   **Aggressive Anti-Scam Shield:** Real-time link filtering against known malicious domains.
*   **Anti-Spam Engine:** High-speed Regex matching for common spam patterns.
*   **New Member Gatekeeping:** Auto-restricting new members (e.g., mute for first 5 minutes or no links allowed).
*   **Admin Fail-Safe:** Hardcoded whitelist for group owners/admins.
*   **Tombstone & Appeal:** Informative deletion messages with a manual appeal button for human oversight.

### Post-MVP Features
**Phase 2 (Growth):**
*   **Respect Pillar:** Basic sentiment analysis to detect interpersonal misconduct and verbal harassment.
*   **Reputation Network:** Initial implementation of the cross-community Global Blocklist.
*   **Admin Dashboard:** A web-based interface for managing rules and viewing "Battle Reports" across multiple groups.

### Expansion Features
**Phase 3 (Expansion):**
*   **Predictive Shield:** AI-powered intent detection during the join phase.
*   **Self-Healing Rules:** The bot automatically updates its own Regex patterns based on global raid trends.

### Risk Mitigation Strategy
**Technical Risks:** Telegram API rate limits. *Mitigation:* Priority action queueing and "Raid Mode" global mutes.
**Market Risks:** "False Positive" fatigue. *Mitigation:* Transparent "Tombstone" messages and frictionless human appeals.
**Resource Risks:** Complexity of asynchronous scaling. *Mitigation:* Start with a single-worker architecture and scale horizontally as needed.

## Functional Requirements

### Threat Mitigation (Anti-Spam & Anti-Scam)
*   **FR1:** System can detect and delete messages containing blacklisted link patterns in real-time.
*   **FR2:** System can detect and delete messages matching configured Regex spam patterns.
*   **FR3:** System can identify coordinated "Spam Raids" based on message velocity and source account age.
*   **FR4:** System can automatically enter "Raid Mode" (global group mute) when a threat threshold is exceeded.
*   **FR5:** System can leave a "Tombstone" message explaining why a post was deleted.

### Member Gatekeeping & Lifecycle
*   **FR6:** System can greet new members with customizable group rules and welcome messages.
*   **FR7:** System can apply temporary restrictions (e.g., "Mute" or "No Links") to new members for a configurable duration.
*   **FR8:** System can distinguish between "New Members," "Vetted Members," and "Whitelisted Admins."
*   **FR9:** System can enforce a join-phase challenge (e.g., CAPTCHA) to prevent automated bot entries.

### Admin & Moderator Controls
*   **FR10:** Admins can manually Ban, Mute, or Warn users via bot commands.
*   **FR11:** System can provide a hardcoded fail-safe to prevent the bot from acting against the Group Owner or authorized Admins.
*   **FR12:** System can expose a log of all autonomous actions for administrative audit.
*   **FR13:** Admins can configure bot sensitivity levels and specific rule toggles (e.g., enable/disable Link Filter).

### Accountability & Appeals
*   **FR14:** Banned or restricted users can initiate an automated "Appeal" request.
*   **FR15:** Admins can review, approve, or deny appeals through a private moderation channel.
*   **FR16:** System can automatically reverse bot actions (unban/unmute) upon admin approval of an appeal.

### Data Privacy & Operations
*   **FR17:** System can automatically purge message content logs and user-identifiable data after a 7-day TTL.
*   **FR18:** System can maintain long-term user "Reputation Scores" without storing actual message history.
*   **FR19:** System can verify the authenticity of incoming Telegram updates via secret token validation.

## Non-Functional Requirements

### Performance
*   **Latency:** The end-to-end processing time for automated moderation (detection ➔ decision ➔ deletion) must be **< 300ms** for 95% of events.
*   **Throughput:** The system must handle a sustained throughput of **20 messages per second** per bot instance without exceeding latency targets.
*   **Real-time Response:** Command responses (e.g., `/ban`) must be acknowledged and executed within **500ms**.

### Security
*   **Source Validation:** Mandatory validation of the `X-Telegram-Bot-Api-Secret-Token` header for all incoming webhooks to prevent spoofing.
*   **Secret Management:** Bot tokens and API keys must be managed via secure environment variables or a dedicated secret manager; they must never be hardcoded or logged.
*   **Identity Guard:** The bot must verify admin status against a hardcoded "Immutable Owner ID" before executing any configuration changes.

### Scalability & Reliability
*   **Uptime:** Target availability of **99.9%**.
*   **Graceful Degradation:** In the event of an external API failure (e.g., CAS/SpamWatch is down), the bot must fail-safe to its local Regex/Link rules rather than stopping moderation.
*   **Horizontal Scaling:** The worker architecture must support horizontal scaling to handle "Flash Raids" across multiple communities.

### Integration
*   **Lookup Performance:** External reputation lookups (CAS/SpamWatch) must complete in **< 150ms**.
*   **Resilient Caching:** Results from external APIs must be cached locally for **60 minutes** to maintain performance and reduce external API dependency.
