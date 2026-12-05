from fastapi import Request

from modules.auth_service_web.actions.check_web_service_access_auth import check_web_service_access_auth
from modules.auth_user_web.model.user import WebUserAuth
from modules.session_user_web.usecases.access import access_web_session_usecase
from shared.utils.fastapis.get_client_ip import get_client_ip
from shared.utils.fastapis.get_client_user_agent_str import get_client_user_agent_str
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


async def check_web_user_auth_usecase(
        request: Request,
        postgres: AppPostgres,
        redis: AppRedis,
) -> WebUserAuth | None:
    access_jwtb = check_web_service_access_auth(request)

    if not access_jwtb:
        return None

    session = await access_web_session_usecase(
        access_jwtb=access_jwtb,
        user_ip=get_client_ip(request),
        user_agent_str=get_client_user_agent_str(request),
        postgres=postgres,
        redis=redis,
    )

    auth = WebUserAuth(
        session_id=session.id,
        user_id=session.user_id,
        web_access_jwtb=access_jwtb,
    )

    return auth
