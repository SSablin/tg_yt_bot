async def upsert_session(pool, chat_id, message_id, user_id, query, current_page):
    async with pool.acquire() as conn, conn.transaction():
        await conn.execute(
            """
                INSERT INTO sessions 
                (chat_id, message_id, user_id, query, current_page)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT (chat_id, message_id)
                DO UPDATE SET
                    query = EXCLUDED.query,
                    current_page = EXCLUDED.current_page
                """,
            chat_id,
            message_id,
            user_id,
            query,
            current_page,
        )


async def upsert_page(
    pool, chat_id, message_id, page_number, videos, next_token, prev_token
):
    async with pool.acquire() as conn, conn.transaction():
        await conn.execute(
            """
                INSERT INTO pages
                (chat_id, message_id, page_number, videos, next_token, prev_token)
                VALUES ($1, $2, $3, $4, $5, $6)
                ON CONFLICT (chat_id, message_id, page_number)
                DO UPDATE SET
                    videos = EXCLUDED.videos,
                    next_token = EXCLUDED.next_token,
                    prev_token = EXCLUDED.prev_token
                """,
            chat_id,
            message_id,
            page_number,
            videos,
            next_token,
            prev_token,
        )
