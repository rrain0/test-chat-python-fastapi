from modules.session_user_tg_bot.postgres.repo.delete_by_tg_user_id import pg_delete_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.key.by_tg_user_id import rd_key_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.repo.session import rd_delete_tg_bot_session
from shared.utils.postgress.postgres_session import Postgres
from shared.utils.rediss.redis_client import AsyncRedisClient
from shared.utils.rediss.watchdog_lock import redis_watchdog_lock


async def commit_remove_tg_bot_session(
        tg_user_id: int,
        postgres: Postgres,
        redis: AsyncRedisClient,
):
    async with redis_watchdog_lock(
        key=rd_key_tg_bot_session_by_tg_user_id(tg_user_id),
        redis=redis,
        on_error=lambda: remove_rd_tg_bot_session(
            tg_user_id=tg_user_id,
            redis=redis,
        ),
    ):
        await remove_tg_bot_session(tg_user_id, postgres, redis)
        await postgres.commit()


async def remove_tg_bot_session(
        tg_user_id: int,
        postgres: Postgres,
        redis: AsyncRedisClient,
):
    await pg_delete_tg_bot_session_by_tg_user_id(tg_user_id, postgres)
    await remove_rd_tg_bot_session(tg_user_id, redis)


async def remove_rd_tg_bot_session(
        tg_user_id: int,
        redis: AsyncRedisClient,
):
    await rd_delete_tg_bot_session(tg_user_id, redis)
