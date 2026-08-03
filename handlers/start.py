from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message, bot: Bot, dispatcher: Dispatcher):
    pool = dispatcher["pool"]   # или dispatcher.get("pool")
    if pool is None:
        await message.answer("Error: no connection with DB")
        return

    async with pool.acquire() as conn:
        result = await conn.fetchval("SELECT 1")
        await message.answer(f"Database answers: {result}")

    if message.from_user:
        name = message.from_user.full_name
    else:
        name = "User"
    await message.answer(f"Hello, {name}!")

    builder = InlineKeyboardBuilder()
    builder.button(text="Search", callback_data="search")
    await message.answer("Select action:", reply_markup=builder.as_markup())
