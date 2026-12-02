from uuid import UUID

from modules.session_user_web.postgres.repo.delete_by_id import pg_delete_web_session_by_id
from modules.session_user_web.redis.repo.grace import rd_delete_grace_web_session
from modules.session_user_web.redis.repo.prev import rd_delete_prev_web_session
from modules.session_user_web.redis.repo.current import rd_delete_current_web_session
from modules.session_user_web.redis.key.by_user_id_session_id import rd_key_web_session_by_user_id_session_id
from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgres
from shared.utils.fastapi_rediss.fastapi_rediss import AsyncRedis
from shared.utils.rediss.watchdog_lock import redis_watchdog_lock


async def commit_remove_web_session(
        user_id: UUID,
        session_id: UUID,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
):
    async with redis_watchdog_lock(
        rd_key_web_session_by_user_id_session_id(user_id, session_id),
        redis,
        on_error=lambda: remove_rd_web_session(
            user_id=user_id,
            session_id=session_id,
            redis=redis,
        ),
    ):
        await remove_web_session(
            user_id=user_id,
            session_id=session_id,
            postgres=postgres,
            redis=redis,
        )
        await postgres.commit()


async def remove_web_session(
        user_id: UUID,
        session_id: UUID,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
):
    await pg_delete_web_session_by_id(session_id, postgres)
    await remove_rd_web_session(user_id, session_id, redis)


async def remove_rd_web_session(
        user_id: UUID,
        session_id: UUID,
        redis: AsyncRedis,
):
    await rd_delete_current_web_session(user_id, session_id, redis)
    await rd_delete_prev_web_session(user_id, session_id, redis)
    await rd_delete_grace_web_session(user_id, session_id, redis)
