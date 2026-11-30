from fastapi import Request
from redis_fastapi import AsyncRedisDep

from core.postgres.setup import AsyncPostgresDep
from modules.auth_service_web.actions.check_web_service_auth import check_web_service_auth
from modules.auth_user_web.model.user import WebUserAuth
from modules.session_user_web.actions.access import commit_access_web_session
from shared.utils.fastapis.get_client_ip import get_client_ip
from shared.utils.fastapis.get_client_user_agent_str import get_client_user_agent_str


async def check_web_user_auth(
        request: Request,
        postgres: AsyncPostgresDep,
        redis: AsyncRedisDep,
) -> WebUserAuth | None:
    access_token = await check_web_service_auth(request)

    if not access_token:
        return None

    session = await commit_access_web_session(
        access_token=access_token,
        user_ip=get_client_ip(request),
        user_agent_str=get_client_user_agent_str(request),
        postgres=postgres,
        redis=redis,
    )

    user_auth = WebUserAuth(
        session_id=session.id,
        user_id=session.user_id,
        web_access_token=access_token,
    )

    return user_auth
