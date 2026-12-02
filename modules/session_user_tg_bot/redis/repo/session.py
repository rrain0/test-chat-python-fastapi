from modules.session_user_tg_bot.redis.entity.tg_bot_session import RdTgBotSession
from modules.session_user_tg_bot.redis.key.by_tg_user_id import rd_key_tg_bot_session_by_tg_user_id
from shared.utils.rediss.redis_client import AsyncRedisClient


async def rd_get_tg_bot_session(
        tg_user_id: int,
        redis: AsyncRedisClient,
) -> RdTgBotSession | None:
    rd_tg_bot_session_json_str = await redis.get(
        rd_key_tg_bot_session_by_tg_user_id(tg_user_id)
    )
    if not rd_tg_bot_session_json_str:
        return None
    return RdTgBotSession.model_validate_json(rd_tg_bot_session_json_str)


async def rd_set_tg_bot_session(
        session: RdTgBotSession,
        redis: AsyncRedisClient,
):
    return await redis.set(
        name=rd_key_tg_bot_session_by_tg_user_id(session.tg_user_id),
        value=session.model_dump_json(),
        exat=session.session_expires_at,
    )


async def rd_delete_tg_bot_session(
        tg_user_id: int,
        redis: AsyncRedisClient,
):
    return await redis.delete(
        rd_key_tg_bot_session_by_tg_user_id(tg_user_id)
    )
