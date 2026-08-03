import asyncio
import logging

import asyncpg

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN, DB_CONFIG
from database import init_db
from handlers.start import router as start_router
from handlers.search import router as search_router


async def main():
    logging.basicConfig(level=logging.INFO)
    # Ensure BOT_TOKEN is present (narrow type from Optional[str] to str for the Bot constructor)
    assert BOT_TOKEN is not None, "BOT_TOKEN is not set"
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(start_router)
    dp.include_router(search_router)

    pool = await asyncpg.create_pool(
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        host=DB_CONFIG["host"],
        port=DB_CONFIG.get("port", 5432),
        min_size=5,
        max_size=20,
    )

    await init_db(pool)

    logging.info("Pool connections with DB was successfully created")

    dp["pool"] = pool

    async def on_shutdown():
        await pool.close()
        logging.info("Pool connections was closed")

    dp.shutdown.register(on_shutdown)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
