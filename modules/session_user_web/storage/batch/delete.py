from uuid import UUID

from modules.session_user_web.postgres.crud.delete_by_id import pg_delete_web_session_by_id
from modules.session_user_web.redis.batch.all import rd_delete_web_session_batch
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_client import AppRedisClient


async def stor_delete_web_session_batch(
        user_id: UUID,
        session_id: UUID,
        postgres: AppPostgres,
        redis: AppRedisClient,
):
    await pg_delete_web_session_by_id(session_id, postgres)
    await rd_delete_web_session_batch(user_id, session_id, redis)
