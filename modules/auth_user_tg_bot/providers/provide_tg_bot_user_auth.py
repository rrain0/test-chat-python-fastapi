from typing import Annotated
from fastapi import Depends
from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from shared.utils.fastapi_postgress.fastapi_postgress import IsolatedPostgresDep
from modules.auth_user_tg_bot.actions.check_tg_bot_user_auth import check_tg_bot_user_auth

from modules.auth_user_tg_bot.model.user import TgBotUserAuth
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.utils.fastapi_rediss.fastapi_rediss import IsolatedRedisDep


async def provide_tg_bot_user_auth(
        request: Request,
        postgres: IsolatedPostgresDep,
        redis: IsolatedRedisDep,
) -> TgBotUserAuth:
    tg_bot_user_auth = await check_tg_bot_user_auth(request, postgres, redis)

    if tg_bot_user_auth:
        return tg_bot_user_auth

    raise api_error_case_to_exception(unauthorized_service_error_case)



ProvideTgBotUserAuthDep = Annotated[TgBotUserAuth, Depends(provide_tg_bot_user_auth)]
