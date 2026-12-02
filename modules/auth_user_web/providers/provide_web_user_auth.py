from typing import Annotated
from fastapi import Depends
from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from shared.utils.fastapi_postgress.fastapi_postgress import IsolatedPostgresDep
from modules.auth_user_web.actions.check_web_user_auth import check_web_user_auth
from modules.auth_user_web.model.user import WebUserAuth
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.utils.fastapi_rediss.fastapi_rediss import IsolatedRedisDep


async def provide_web_user_auth(
        request: Request,
        postgres: IsolatedPostgresDep,
        redis: IsolatedRedisDep,
) -> WebUserAuth:
    web_user_auth = await check_web_user_auth(request, postgres, redis)

    if web_user_auth:
        return web_user_auth

    raise api_error_case_to_exception(unauthorized_service_error_case)



ProvideWebUserAuthDep = Annotated[WebUserAuth, Depends(provide_web_user_auth)]
