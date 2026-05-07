import asyncio
import logging
from app.bot import bot, dp
from app.handlers import start, convert, history, errors
from app.handlers import payment
from app.middlewares.user_middleware import UserMiddleware
from app.middlewares.throttling import ThrottlingMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting bot...")
    
    # Include routers
    dp.include_router(errors.router)
    dp.include_router(start.router)
    dp.include_router(convert.router)
    dp.include_router(history.router)
    dp.include_router(payment.router)

    # Setup middlewares
    dp.message.middleware(ThrottlingMiddleware())
    dp.message.middleware(UserMiddleware())
    dp.callback_query.middleware(UserMiddleware())

    # Start polling
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
