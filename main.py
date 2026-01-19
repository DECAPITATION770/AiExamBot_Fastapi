import asyncio
import logging

from aiogram import Bot, Dispatcher, F, types
from aiogram.exceptions import TelegramAPIError

from fastapi import FastAPI, Request, HTTPException
from aiogram.types import Update
from aiogram.utils.i18n import I18n, FSMI18nMiddleware

from i18n import i18n_bot, i18n_buy_script
from core.configs import settings
from core import db
from handlers import *
from middlewares.lang import LangMiddleware


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()

dp.include_router(base_router)
dp.include_router(buy_script_router)
dp.include_router(for_admins_router)
dp.include_router(my_scripts_router)
dp.include_router(set_language_router)
dp.include_router(refferal_router)

dp.update.middleware(FSMI18nMiddleware(i18n_bot))
dp.update.middleware(FSMI18nMiddleware(i18n_buy_script))
dp.message.middleware(LangMiddleware())
dp.callback_query.middleware(LangMiddleware())

app = FastAPI()

@app.post("/webhook")
async def telegram_webhook(request: Request):
    body = await request.body()
    try:
        update = types.Update.model_validate_json(body)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid update")
    await dp.feed_webhook_update(bot, update)
    return {"ok": True}

@app.on_event("startup")
async def on_startup():
    try:
        url = f"{settings.WEBHOOK_BASE_URL}"
        await bot.delete_webhook(drop_pending_updates=True)
        await bot.set_webhook(
            url=url,
            allowed_updates=["message", "callback_query"],
        )
        print(f"✅ Webhook successfully set to: {url}")
    finally:
        await bot.session.close()

@app.on_event("startup")
async def on_startup():
    await db.init_db()
    logger.info("Database initialized")

@app.on_event("shutdown")
async def on_shutdown():
    await db.close_db()
    logger.info("Database connection closed")


async def main():
    await db.init_db()
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Webhook deleted, starting polling...")
    except TelegramAPIError as e:
        logger.exception("Failed to delete webhook: %s", e)
    try:
        logger.info("Starting polling...")
        await dp.start_polling(bot)
    except (KeyboardInterrupt, SystemExit):
        logger.warning("Stopped by user")
    except TelegramAPIError as e:
        logger.exception("Telegram error: %s", e)
    finally:
        await bot.session.close()
        await db.close_db()
        logger.info("Bot session closed")


if __name__ == "__main__":
    asyncio.run(main())
