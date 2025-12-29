from typing import List, Optional
import re
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)

class ModerationService:
    def __init__(self):
        # Initial local blacklist
        self.blacklisted_domains = {
            "bit.ly", "t.co", "tinyurl.com",  # Shorteners often used for scams
            "free-crypto-giveaway.com", "login-telegram-verify.com",
            "drainer-app.net", "phishing-site.xyz"
        }
        
        # Compiled regex for spam patterns (Epic 1.4)
        self.spam_patterns = [
            re.compile(r"free\s+crypto", re.IGNORECASE),
            re.compile(r"earn\s+\d+\$\s+daily", re.IGNORECASE),
            re.compile(r"invest\s+and\s+get\s+rich", re.IGNORECASE),
            re.compile(r"click\s+here\s+to\s+claim", re.IGNORECASE),
        ]
        
        # Aggressive/Respect Pillar patterns (Epic 4.1)
        self.aggressive_patterns = [
            re.compile(r"(fuck|shit|bitch|idiot|stupid|moron)", re.IGNORECASE),
            re.compile(r"you\s+are\s+a\s+(faggot|retard|cunt)", re.IGNORECASE),
            re.compile(r"shut\s+up", re.IGNORECASE),
            re.compile(r"go\s+die", re.IGNORECASE),
        ]

    def is_blacklisted_link(self, url: str) -> bool:
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Remove www.
            if domain.startswith("www."):
                domain = domain[4:]
            
            # Check if domain or any suffix matches
            # e.g. scam.bit.ly should match bit.ly
            parts = domain.split('.')
            for i in range(len(parts)):
                subdomain = '.'.join(parts[i:])
                if subdomain in self.blacklisted_domains:
                    return True
            
            return False
        except Exception as e:
            logger.error(f"Error parsing URL {url}: {e}")
            return False

    def check_spam(self, text: str) -> Optional[str]:
        if not text:
            return None
        
        # Basic obfuscation handling (v -> u, etc.)
        # This is a simple version
        normalized_text = text.lower().replace('v', 'u').replace('0', 'o').replace('1', 'i')
        
        for pattern in self.spam_patterns:
            if pattern.search(normalized_text):
                return pattern.pattern
        
        return None

    def check_aggression(self, text: str) -> Optional[str]:
        if not text:
            return None
        
        normalized_text = text.lower()
        for pattern in self.aggressive_patterns:
            if pattern.search(normalized_text):
                return pattern.pattern
        
        return None

moderation_service = ModerationService()
