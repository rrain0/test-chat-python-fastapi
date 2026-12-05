from typing import Annotated
from fastapi import Depends
from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from shared.utils.fastapi_postgress.fastapi_postgress import IsolatedAppPostgresDep
from modules.auth_user.model.user import UserAuth
from modules.auth_user_tg_bot.usecases.check_tg_bot_user_auth import check_tg_bot_user_auth_usecase
from modules.auth_user_web.usecases.check_web_user_auth import check_web_user_auth_usecase
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.utils.fastapi_rediss.fastapi_rediss import IsolatedAppRedisDep


async def provide_user_auth(
        request: Request,
        postgres: IsolatedAppPostgresDep,
        redis: IsolatedAppRedisDep,
) -> UserAuth:
    web_user_auth = await check_web_user_auth_usecase(request, postgres, redis)

    if web_user_auth:
        return UserAuth(
            session_id=web_user_auth.session_id,
            user_id=web_user_auth.user_id,
        )

    tg_bot_user_auth = await check_tg_bot_user_auth_usecase(request, postgres, redis)

    if tg_bot_user_auth:
        return UserAuth(
            session_id=tg_bot_user_auth.session_id,
            user_id=tg_bot_user_auth.user_id,
        )

    raise api_error_case_to_exception(unauthorized_service_error_case)



ProvideUserAuthDep = Annotated[
    UserAuth,
    Depends(provide_user_auth),
]
