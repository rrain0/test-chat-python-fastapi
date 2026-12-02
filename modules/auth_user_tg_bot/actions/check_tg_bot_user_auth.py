from fastapi import Request

from modules.auth_service_tg_bot.actions.check_tg_bot_service_auth import check_tg_bot_service_auth
from modules.auth_user_tg_bot.model.user import TgBotUserAuth
from modules.session_user_tg_bot.actions.access import commit_access_tg_bot_session
from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgres
from shared.utils.fastapi_rediss.fastapi_rediss import AsyncRedis


async def check_tg_bot_user_auth(
        request: Request,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
) -> TgBotUserAuth | None:
    access_token = await check_tg_bot_service_auth(request)

    if not access_token:
        return None

    session = await commit_access_tg_bot_session(
        access_token=access_token,
        postgres=postgres,
        redis=redis,
    )

    user_auth = TgBotUserAuth(
        session_id=session.id,
        user_id=session.user_id,
        tg_user_id=session.tg_user_id,
        tg_bot_access_token=access_token,
    )

    return user_auth
