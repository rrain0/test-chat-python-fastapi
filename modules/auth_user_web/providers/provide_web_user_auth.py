from typing import Annotated
from fastapi import Depends
from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from shared.utils.fastapi_postgress.fastapi_postgress import IsolatedAppPostgresDep
from modules.auth_user_web.usecases.check_web_user_auth import check_web_user_auth_usecase
from modules.auth_user_web.model.user import WebUserAuth
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.utils.fastapi_rediss.fastapi_rediss import IsolatedAppRedisDep


async def provide_web_user_auth(
        request: Request,
        postgres: IsolatedAppPostgresDep,
        redis: IsolatedAppRedisDep,
) -> WebUserAuth:
    auth = await check_web_user_auth_usecase(request, postgres, redis)

    if auth:
        return auth

    raise api_error_case_to_exception(unauthorized_service_error_case)



ProvideWebUserAuthDep = Annotated[
    WebUserAuth,
    Depends(provide_web_user_auth),
]
