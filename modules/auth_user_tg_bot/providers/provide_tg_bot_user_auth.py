from typing import Annotated
from fastapi import Depends
from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from shared.utils.fastapi_postgress.fastapi_postgress import IsolatedAppPostgresDep
from modules.auth_user_tg_bot.usecases.check_tg_bot_user_auth import check_tg_bot_user_auth_usecase

from modules.auth_user_tg_bot.model.user import TgBotUserAuth
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.utils.fastapi_rediss.fastapi_rediss import IsolatedAppRedisDep


async def provide_tg_bot_user_auth(
        request: Request,
        postgres: IsolatedAppPostgresDep,
        redis: IsolatedAppRedisDep,
) -> TgBotUserAuth:
    auth = await check_tg_bot_user_auth_usecase(request, postgres, redis)

    if auth:
        return auth

    raise api_error_case_to_exception(unauthorized_service_error_case)



ProvideTgBotUserAuthDep = Annotated[
    TgBotUserAuth,
    Depends(provide_tg_bot_user_auth),
]
