import json
import logging

from aiogram import Dispatcher, Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, ReplyKeyboardRemove

from database.db import upsert_page, upsert_session
from keyboards.inline import videos_keyboard
from states.search import Search
from youtube.api import search_videos

router = Router()

logger = logging.getLogger(__name__)


@router.message(Command("search"))
async def command_search_handler(message: types.Message, state: FSMContext) -> None:
    await state.set_state(Search.waiting_for_query)
    await message.answer(
        "What's your search?",
        reply_markup=ReplyKeyboardRemove(),
    )


@router.message(Search.waiting_for_query)
async def show_search_results(
    message: types.Message, state: FSMContext, dispatcher: Dispatcher
) -> None:
    pool = dispatcher["pool"]
    if pool is None:
        await message.answer("Error: no connection with DB")
        return

    query = message.text
    if not query:
        return

    await message.answer(f"You searched: {query}")

    videos, next_page_token, prev_page_token = await search_videos(query, "")

    keyboard = await videos_keyboard(videos, next_page_token, prev_page_token)
    sent_msg = await message.answer("Search results:", reply_markup=keyboard)

    await upsert_session(
        pool,
        chat_id=message.chat.id,
        message_id=sent_msg.message_id,
        user_id=message.from_user.id,
        query=query,
        current_page=0
    )
    await upsert_page(
        pool,
        chat_id=message.chat.id,
        message_id=sent_msg.message_id,
        page_number=0,
        videos=json.dumps(videos),
        next_token=next_page_token,
        prev_token=prev_page_token
    )
    await state.clear()


@router.message(Command("cancel"))
@router.message(lambda message: message.text and message.text.casefold() == "cancel")
async def cancel_handler(message: types.Message, state: FSMContext) -> None:
    """
    Allow user to cancel any action
    """
    current_state = await state.get_state()
    if current_state is None:
        return

    logger.info("Cancelling state %r", current_state)
    await state.clear()
    await message.answer(
        "Cancelled.",
        reply_markup=ReplyKeyboardRemove(),
    )


@router.callback_query(F.data == "search")
async def search_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Search.waiting_for_query)
    if callback.message:
        await callback.message.answer(
            "Enter search response:", reply_markup=ReplyKeyboardRemove()
        )
    await callback.answer()
