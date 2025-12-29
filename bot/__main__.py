import asyncio
import logging
import sys
import os

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.client.default import DefaultBotProperties

from config.settings import settings
from bot.middlewares.auth import AuthMiddleware
from bot.middlewares.member_status import MemberStatusMiddleware
from bot.middlewares.raid_monitor import RaidMonitorMiddleware
from bot.middlewares.queue_producer import QueueProducerMiddleware
from db.redis_store import redis_client
from bot.services.queue_worker import worker_loop

async def main() -> None:
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    # Initialize Bot and Dispatcher
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    storage = RedisStorage(redis=redis_client)
    dp = Dispatcher(storage=storage)

    # Core Auth Middleware (always needed)
    dp.update.outer_middleware(AuthMiddleware())
    dp.update.outer_middleware(MemberStatusMiddleware())
    dp.update.outer_middleware(RaidMonitorMiddleware())
    
    # Include handlers
    from bot.handlers import anti_scam, anti_spam, admin_tools, gatekeeping, respect
    dp.include_router(anti_scam.router)
    dp.include_router(anti_spam.router)
    dp.include_router(admin_tools.router)
    dp.include_router(gatekeeping.router)
    dp.include_router(respect.router)

    run_mode = os.getenv("RUN_MODE", "polling").lower()

    if run_mode == "worker":
        logger = logging.getLogger(__name__)
        logger.info("Running in WORKER mode")
        await worker_loop(bot, dp)
    elif run_mode == "webhook":
        # In webhook mode, we push to queue and return 200 OK
        dp.update.outer_middleware(QueueProducerMiddleware())
        # Here you would start a web server (FastAPI/aiohttp)
        # For this example, we'll just log it.
        logging.info("Running in WEBHOOK (Listener) mode - Web server not implemented yet")
    else:
        # Default: Polling (for development)
        logging.info("Running in POLLING mode")
        await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped")
