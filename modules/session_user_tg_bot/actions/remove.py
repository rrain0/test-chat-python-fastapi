from modules.session_user_tg_bot.postgres.repo.delete_by_tg_user_id import pg_delete_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.key.by_tg_user_id import rd_key_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.repo.session import rd_delete_tg_bot_session
from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgres
from shared.utils.fastapi_rediss.fastapi_rediss import AsyncRedis
from shared.utils.rediss.watchdog_lock import redis_watchdog_lock


async def commit_remove_tg_bot_session(
        tg_user_id: int,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
):
    async with redis_watchdog_lock(
        rd_key_tg_bot_session_by_tg_user_id(tg_user_id),
        redis,
        on_error=lambda: remove_rd_tg_bot_session(
            tg_user_id=tg_user_id,
            redis=redis,
        ),
    ):
        await remove_tg_bot_session(tg_user_id, postgres, redis)
        await postgres.commit()


async def remove_tg_bot_session(
        tg_user_id: int,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
):
    await pg_delete_tg_bot_session_by_tg_user_id(tg_user_id, postgres)
    await remove_rd_tg_bot_session(tg_user_id, redis)


async def remove_rd_tg_bot_session(
        tg_user_id: int,
        redis: AsyncRedis,
):
    await rd_delete_tg_bot_session(tg_user_id, redis)
