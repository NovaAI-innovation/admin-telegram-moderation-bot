import re
from typing import List
from aiogram.types import Message

# Simple regex for URL detection if entities are not enough
URL_PATTERN = re.compile(
    r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
)

def extract_links(message: Message) -> List[str]:
    links = []
    
    # 1. Check message entities (most reliable)
    if message.entities:
        for entity in message.entities:
            if entity.type == "url":
                links.append(message.text[entity.offset:entity.offset + entity.length])
            elif entity.type == "text_link":
                links.append(entity.url)
    
    # 2. Fallback to regex for plain text (in case entities are missed or for caption)
    text_to_check = message.text or message.caption or ""
    regex_links = URL_PATTERN.findall(text_to_check)
    for link in regex_links:
        if link not in links:
            links.append(link)
            
    return links
