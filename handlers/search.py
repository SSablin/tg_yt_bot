import logging

from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, ReplyKeyboardRemove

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
async def show_search_results(message: types.Message, state: FSMContext) -> None:
    query = message.text
    if not query:
        return

    await message.answer(f"You searched: {query}")
    await search_videos(query, "")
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


@router.callback_query(lambda c: c.data == "search")
async def search_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Search.waiting_for_query)
    if callback.message:
        await callback.message.answer(
            "Enter search response:", reply_markup=ReplyKeyboardRemove()
        )
    await callback.answer()
