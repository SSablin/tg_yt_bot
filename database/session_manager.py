import asyncpg


async def get_session(pool, chat_id, message_id) -> asyncpg.Record:
    async with pool.acquire() as conn, conn.transaction():
        return await conn.fetchrow(
            """
            SELECT query, current_page
            FROM sessions
            WHERE chat_id = $1 AND message_id = $2 
            """,
            chat_id,
            message_id,
        )


async def get_page(pool, chat_id, message_id, page_number) -> asyncpg.Record:
    async with pool.acquire() as conn, conn.transaction():
        return await conn.fetchrow(
            """
            SELECT videos, next_token, prev_token
            FROM pages
            WHERE chat_id = $1 AND message_id = $2 AND page_number = $3
            """,
            chat_id,
            message_id,
            page_number,
        )


async def update_current_page(pool, chat_id, message_id, new_page):
    async with pool.acquire() as conn, conn.transaction():
        await conn.execute(
            """
            UPDATE sessions
            SET current_page = $1
            WHERE chat_id = $2 AND message_id = $3
            """,
            new_page,
            chat_id,
            message_id,
        )


async def delete_session(pool, chat_id, message_id):
    async with pool.acquire() as conn, conn.transaction():
        await conn.execute(
            """
            DELETE
            FROM sessions
            WHERE chat_id = $1 AND message_id = $2
            """,
            chat_id,
            message_id,
        )
