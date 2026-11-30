from typing import Annotated
from fastapi import Depends
from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from modules.auth_service_tg_bot.actions.check_tg_bot_service_auth import check_tg_bot_service_auth

from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.backend.modules.session_service_tg_bot.jwt_access.token import TgBotAccessToken


async def provide_tg_bot_service_auth(
        request: Request,
) -> TgBotAccessToken:
    access_token = await check_tg_bot_service_auth(request)

    if not access_token:
        raise api_error_case_to_exception(unauthorized_service_error_case)

    return access_token



ProvideTgBotServiceAuthDep = Annotated[TgBotAccessToken, Depends(provide_tg_bot_service_auth)]
