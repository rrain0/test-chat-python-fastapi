from modules.session_user_tg_bot.postgres.crud.delete_by_tg_user_id import pg_delete_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.crud.session import rd_delete_tg_bot_session
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_client import AppRedisClient


async def stor_delete_tg_bot_session(
        tg_user_id: int,
        postgres: AppPostgres,
        redis: AppRedisClient,
):
    await pg_delete_tg_bot_session_by_tg_user_id(tg_user_id, postgres)
    await rd_delete_tg_bot_session(tg_user_id, redis)
