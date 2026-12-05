from modules.session_user_tg_bot.redis.lock_keys.by_tg_user_id import rd_key_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.crud.session import rd_delete_tg_bot_session
from modules.session_user_tg_bot.storage.batch.delete import stor_delete_tg_bot_session
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


async def remove_tg_bot_session_usecase(
        tg_user_id: int,
        postgres: AppPostgres,
        redis: AppRedis,
):
    await redis.lock(
        key=rd_key_tg_bot_session_by_tg_user_id(tg_user_id),
        on_error=lambda: rd_delete_tg_bot_session(
            tg_user_id=tg_user_id,
            redis=redis.client,
        ),
    )
    await stor_delete_tg_bot_session(
        tg_user_id=tg_user_id,
        postgres=postgres,
        redis=redis.client,
    )
    await postgres.commit()
    await redis.ready()
