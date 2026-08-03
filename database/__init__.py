import asyncpg

async def init_db(pool: asyncpg.Pool) -> None:
    async with pool.acquire() as conn:
        async with conn.transaction():
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    chat_id BIGINT,
                    message_id BIGINT,
                    user_id BIGINT,
                    query TEXT,
                    current_page INTEGER,
                    PRIMARY KEY (chat_id, message_id)
                )
            """)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS pages (
                    chat_id BIGINT,
                    message_id BIGINT,
                    page_number INTEGER,
                    videos TEXT,  -- JSON string
                    next_token TEXT,
                    prev_token TEXT,
                    PRIMARY KEY (chat_id, message_id, page_number),
                    FOREIGN KEY (chat_id, message_id)
                        REFERENCES sessions (chat_id, message_id)
                        ON DELETE CASCADE
                )
            """)
