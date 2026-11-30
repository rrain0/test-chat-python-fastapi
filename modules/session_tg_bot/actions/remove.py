from uuid import UUID

from modules.session_tg_bot.postgres.repo.delete_by_tg_user_id import pg_delete_tg_bot_session_by_tg_user_id
from shared.utils.postgres.async_postgres import AsyncPostgres
from shared.utils.rediss.async_redis import AsyncRedis
from shared.utils.rediss.watchdog_lock import redis_watchdog_lock


async def commit_remove_tg_bot_session(
        user_id: UUID,
        tg_user_id: int,
        session_id: UUID,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
):
    await pg_delete_tg_bot_session_by_tg_user_id(tg_user_id, postgres)
    await postgres.commit()
