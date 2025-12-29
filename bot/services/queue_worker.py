import asyncio
import json
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import Update
from db.redis_store import redis_client
from bot.utils.constants import QUEUE_NAME
from config.settings import settings

logger = logging.getLogger(__name__)

async def worker_loop(bot: Bot, dp: Dispatcher):
    logger.info("Queue worker started")
    while True:
        try:
            result = await redis_client.blpop(QUEUE_NAME, timeout=5)
            if result:
                _, payload = result
                event_data = json.loads(payload)
                
                # If it's an incoming update, feed it to dispatcher
                if event_data.get("event") == "safety.incoming":
                    update_dict = event_data.get("data")
                    update = Update.model_validate(update_dict)
                    
                    # Feed to dispatcher
                    # We need to make sure we don't cause an infinite loop 
                    # if the dispatcher has the QueueProducerMiddleware
                    await dp.feed_update(bot, update)
                    
        except Exception as e:
            logger.error(f"Error in worker loop: {e}")
            await asyncio.sleep(1)
