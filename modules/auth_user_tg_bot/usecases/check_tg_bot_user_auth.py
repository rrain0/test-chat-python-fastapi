from fastapi import Request

from modules.auth_service_tg_bot.actions.check_tg_bot_service_auth import check_tg_bot_service_auth
from modules.auth_user_tg_bot.model.user import TgBotUserAuth
from modules.session_user_tg_bot.usecases.access import access_tg_bot_session_usecase
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


async def check_tg_bot_user_auth_usecase(
        request: Request,
        postgres: AppPostgres,
        redis: AppRedis,
) -> TgBotUserAuth | None:
    access_jwtb = check_tg_bot_service_auth(request)

    if not access_jwtb:
        return None

    session = await access_tg_bot_session_usecase(
        access_jwtb=access_jwtb,
        postgres=postgres,
        redis=redis,
    )

    auth = TgBotUserAuth(
        session_id=session.id,
        user_id=session.user_id,
        tg_user_id=session.tg_user_id,
        tg_bot_access_jwtb=access_jwtb,
    )

    return auth
