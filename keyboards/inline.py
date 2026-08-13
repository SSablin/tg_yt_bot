import json
import logging

from aiogram import Dispatcher, F, Router, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from database.db import upsert_page, upsert_session
from database.session_manager import get_page, get_session, update_current_page
from youtube.api import search_videos

router = Router()



async def videos_keyboard(videos, next_page_token, prev_page_token):
    buttons = []
    for video in videos:
        buttons.append(
            [
                InlineKeyboardButton(
                    text=video["title"], callback_data=f"video:{video['videoId']}"
                )
            ]
        )
    nav_row = []
    if prev_page_token is not None:
        nav_row.append(InlineKeyboardButton(text="back", callback_data="nav:back"))
    if next_page_token is not None:
        nav_row.append(InlineKeyboardButton(text="forward", callback_data="nav:next"))
    if nav_row:
        buttons.append(nav_row)

    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.callback_query(F.data.startswith("video:"))
async def handle_video_callback(callback: types.CallbackQuery):
    if callback.data:
        video_id = callback.data.split(":", 1)[1]

        if callback.message:
            await callback.message.answer(f"https://youtu.be/{video_id}")

    await callback.answer()


@router.callback_query(F.data.startswith("nav:"))
async def handle_page_token(callback: types.CallbackQuery, dispatcher: Dispatcher):
    logger = logging.getLogger(__name__)
    pool = dispatcher["pool"]
    if pool is None:
        if callback.message:
            await callback.message.answer("Error: no connection with DB")
            return

    if callback.data:
        action = callback.data.split(":", 1)[1]
        if callback.message:
            chat_id = callback.message.chat.id
            message_id = callback.message.message_id
            session = await get_session(pool, chat_id, message_id)
            query = session["query"]
            current_page = session["current_page"]

            if action == "next":

                page = await get_page(pool, chat_id, message_id, current_page + 1)

                if page:
                    videos = json.loads(page["videos"])
                    next_page_token = page["next_token"]
                    prev_page_token = page["prev_token"]
                else:
                    page = await get_page(pool, chat_id, message_id, current_page)
                    next_token = page["next_token"]

                    videos, next_page_token, prev_page_token = await search_videos(
                        query, next_token
                    )

                    videos_json = json.dumps(videos)
                    await upsert_page(
                        pool,
                        chat_id,
                        message_id,
                        current_page + 1,
                        videos_json,
                        next_page_token,
                        prev_page_token,
                    )

                await update_current_page(pool, chat_id, message_id, current_page + 1)

                keyboard = await videos_keyboard(
                    videos, next_page_token, prev_page_token
                )
                await callback.message.edit_reply_markup(reply_markup=keyboard)
                await callback.answer()
            elif action == "back":
                if current_page > 0:
                    page = await get_page(pool, chat_id, message_id, current_page - 1)
                    if page:
                        videos = json.loads(page["videos"])
                        next_page_token = page["next_token"]
                        prev_page_token = page["prev_token"]

                        await update_current_page(pool, chat_id, message_id, current_page - 1)

                        keyboard = await videos_keyboard(
                            videos, next_page_token, prev_page_token
                        )

                        try:
                            await callback.message.edit_reply_markup(reply_markup=keyboard)
                        except Exception:
                            pass
                    else:
                        await callback.message.answer("Page not found")
                else:
                    await callback.answer("This is a first page", show_alert=True)
                await callback.answer()

            logger.info(f"Nav action: {action}, current_page: {current_page}, chat_id: {chat_id}, message_id: {message_id}")
