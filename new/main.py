import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
import os

from config import BOT_TOKEN, WEBHOOK_URL
from handlers import router
from database import db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot and dispatcher initialization
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Register routers
dp.include_router(router)

async def on_startup(bot: Bot, base_url: str):
    """Actions on bot startup"""
    logger.info("Bot starting up...")
    
    # Set webhook if URL is provided
    if WEBHOOK_URL:
        await bot.set_webhook(
            url=f"{base_url}/webhook",
            allowed_updates=["message", "callback_query"]
        )
        logger.info(f"Webhook set to {base_url}/webhook")
    else:
        logger.info("Running in polling mode")

async def on_shutdown(bot: Bot):
    """Actions on bot shutdown"""
    logger.info("Bot shutting down...")
    
    # Remove webhook
    if WEBHOOK_URL:
        await bot.delete_webhook()
    
    # Close database connection
    db.client.close()

async def main():
    """Main function"""
    try:
        if WEBHOOK_URL:
            # Webhook mode
            app = web.Application()
            
            # Setup webhook
            webhook_handler = SimpleRequestHandler(
                dispatcher=dp,
                bot=bot
            )
            webhook_handler.register(app, path="/webhook")
            
            # Setup startup and shutdown
            app.on_startup.append(lambda app: on_startup(bot, WEBHOOK_URL))
            app.on_shutdown.append(lambda app: on_shutdown(bot))
            
            # Start webhook
            web.run_app(app, host="0.0.0.0", port=8000)
        else:
            # Polling mode
            await on_startup(bot, "")
            
            try:
                await dp.start_polling(bot)
            finally:
                await on_shutdown(bot)
    except Exception as e:
        logger.error(f"Critical error in main: {e}")
        raise

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot error: {e}")
