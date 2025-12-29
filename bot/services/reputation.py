import asyncio
import aiohttp
import logging
from typing import Optional, Dict
from db.redis_store import redis_client
from db.base import SessionLocal
from db.repositories.user_reputation import UserReputationRepository
from config.settings import settings

logger = logging.getLogger(__name__)

class ReputationService:
    def __init__(self):
        self.cas_api_url = "https://api.cas.chat/check?user_id={user_id}"
        self.spamwatch_api_url = "https://api.spamwatch.org/banlist/{user_id}"
        self.spamwatch_token = settings.custom_rules.get("spamwatch_token") if hasattr(settings, "custom_rules") else None

    async def check_external_reputation(self, user_id: int) -> bool:
        """
        Check if user is blacklisted in CAS or SpamWatch.
        Returns True if blacklisted (scammer), False otherwise.
        """
        cache_key = f"external_rep:{user_id}"
        cached = await redis_client.get(cache_key)
        if cached:
            return cached == "1"

        is_scammer = False
        
        # Run CAS check (timeout 150ms as per NFR10)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.cas_api_url.format(user_id=user_id), timeout=0.15) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if data.get("ok"):
                            is_scammer = True
        except Exception as e:
            logger.error(f"CAS API error: {e}")

        # If SpamWatch token is available, check it too
        if not is_scammer and self.spamwatch_token:
            try:
                headers = {"Authorization": f"Bearer {self.spamwatch_token}"}
                async with aiohttp.ClientSession() as session:
                    async with session.get(self.spamwatch_api_url.format(user_id=user_id), headers=headers, timeout=0.15) as resp:
                        if resp.status == 200:
                            is_scammer = True
            except Exception as e:
                logger.error(f"SpamWatch API error: {e}")

        # Cache result for 60 minutes (NFR11)
        await redis_client.set(cache_key, "1" if is_scammer else "0", ex=3600)
        return is_scammer

    def calculate_risk_score(self, user_id: int) -> float:
        """
        Calculate long-term risk score.
        """
        with SessionLocal() as db:
            repo = UserReputationRepository(db)
            rep = repo.get_reputation(user_id)
            
            # Basic weight logic
            # Warnings have heavy weight
            score = rep.warnings_count * 10.0
            
            # Time factor (Story 4.2) - Simplified for MVP
            # If they have been around, score decreases slightly
            # rep.risk_score = score
            return score

reputation_service = ReputationService()
