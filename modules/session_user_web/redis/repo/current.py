from uuid import UUID

from redis_fastapi.deps import AsyncClient

from modules.session_user_web.redis.key.by_user_id_session_id import rd_key_web_session_by_user_id_session_id
from modules.session_user_web.redis.entity.web_session import RdWebSession


def rd_get_current_user_web_session_key(user_id: UUID, session_id: UUID):
    return f"{rd_key_web_session_by_user_id_session_id(user_id, session_id)}:current"


async def rd_get_current_web_session(
        user_id: UUID,
        session_id: UUID,
        redis: AsyncClient,
) -> RdWebSession | None:
    rd_web_session_json_str = await redis.get(
        rd_get_current_user_web_session_key(user_id, session_id)
    )
    if not rd_web_session_json_str:
        return None
    return RdWebSession.model_validate_json(rd_web_session_json_str)


async def rd_set_current_web_session(
        session: RdWebSession,
        redis: AsyncClient,
):
    return await redis.set(
        name=rd_get_current_user_web_session_key(session.user_id, session.id),
        value=session.model_dump_json(),
        exat=session.refresh_token_expires_at,
    )


async def rd_delete_current_web_session(
        user_id: UUID,
        session_id: UUID,
        redis: AsyncClient,
):
    return await redis.delete(
        rd_get_current_user_web_session_key(user_id, session_id)
    )
