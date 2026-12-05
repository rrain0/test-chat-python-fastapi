from uuid import UUID

from modules.session_user_web.redis.crud.current import rd_get_current_web_session, rd_delete_current_web_session
from modules.session_user_web.redis.crud.grace import rd_get_grace_web_session, rd_delete_grace_web_session
from modules.session_user_web.redis.crud.prev import rd_get_prev_web_session, rd_delete_prev_web_session
from shared.utils.rediss.redis_client import AppRedisClient


async def rd_get_web_session_batch(
        user_id: UUID,
        session_id: UUID,
        redis: AppRedisClient,
):
    return (
        await rd_get_current_web_session(user_id, session_id, redis),
        await rd_get_prev_web_session(user_id, session_id, redis),
        await rd_get_grace_web_session(user_id, session_id, redis),
    )


async def rd_delete_web_session_batch(
        user_id: UUID,
        session_id: UUID,
        redis: AppRedisClient,
):
    await rd_delete_current_web_session(user_id, session_id, redis)
    await rd_delete_prev_web_session(user_id, session_id, redis)
    await rd_delete_grace_web_session(user_id, session_id, redis)
