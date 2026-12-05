from uuid import UUID

from modules.session_user_web.redis.batch.all import rd_delete_web_session_batch
from modules.session_user_web.redis.lock_keys.by_user_id_session_id import rd_key_web_session_by_user_id_session_id
from modules.session_user_web.storage.batch.delete import stor_delete_web_session_batch
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


async def remove_web_session_usecase(
        user_id: UUID,
        session_id: UUID,
        postgres: AppPostgres,
        redis: AppRedis,
):
    await redis.lock(
        key=rd_key_web_session_by_user_id_session_id(
            user_id,
            session_id,
        ),
        on_error=lambda: rd_delete_web_session_batch(
            user_id=user_id,
            session_id=session_id,
            redis=redis.client,
        ),
    )
    await stor_delete_web_session_batch(
        user_id=user_id,
        session_id=session_id,
        postgres=postgres,
        redis=redis.client,
    )
    await postgres.commit()
    await redis.ready()
