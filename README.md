# admin - Telegram Moderation Bot

A high-performance, privacy-first Telegram moderation bot designed to reclaim community safety and order.

## 🚀 Key Features

- **Zero-Latency Foundation:** Asynchronous architecture with a Redis-backed queue for sub-300ms response times.
- **Anti-Scam Shield:** Real-time link filtering against known malicious domains and shorteners.
- **Anti-Spam Engine:** High-speed Regex matching for common spam patterns with obfuscation handling.
- **Intelligent Gatekeeping:** One-click CAPTCHA for new members and automated "Raid Mode" detection.
- **Privacy Shield:** Strict 7-day TTL for message content and metadata-only persistent logs (GDPR compliant).
- **Social Harmony:** Sentiment analysis to flag aggression and enforce cooldown mutes.
- **Frictionless Appeals:** Integrated appeal system with a private moderator review channel.

## 🛠 Tech Stack

- **Language:** Python 3.11+
- **Framework:** [Aiogram v3](https://docs.aiogram.dev/)
- **Database:** PostgreSQL 16 (Persistence)
- **Cache/Queue:** Redis 7 (Volatile State & Message Queue)
- **Containerization:** Docker & Docker Compose

## 📦 Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/NovaAI-innovation/admin-telegram-moderation-bot.git
   cd admin-telegram-moderation-bot
   ```

2. **Configure Environment:**
   Copy `.env.example` to `.env` and fill in your credentials:
   ```bash
   cp .env.example .env
   ```

3. **Deploy with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

## 📜 Documentation

Detailed implementation summaries for each development phase:
- [Epic 1: Foundation & Core Shield](EPIC_1_SUMMARY.md)
- [Epic 2: Gatekeeping & Raid Defense](EPIC_2_SUMMARY.md)
- [Epic 3: Admin Command Center](EPIC_3_SUMMARY.md)
- [Epic 4: Social Harmony & Reputation](EPIC_4_SUMMARY.md)
- [Epic 5: Appeals & Accountability](EPIC_5_SUMMARY.md)
- [Epic 6: Privacy & Lifecycle](EPIC_6_SUMMARY.md)

Planning and architecture artifacts can be found in the `_bmad-output/` directory.

## ⚖️ License

MIT License. See [LICENSE](LICENSE) for details.
