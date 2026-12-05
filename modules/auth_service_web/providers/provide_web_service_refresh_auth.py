from typing import Annotated
from fastapi import Depends
from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from modules.auth_service_web.actions.check_web_service_refresh_auth import check_web_service_refresh_auth
from modules.auth_service_web.jwt_refresh.token import WebRefreshJwtBundle
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case


def provide_web_service_refresh_auth(
        request: Request,
) -> WebRefreshJwtBundle:
    refresh_jwtb = check_web_service_refresh_auth(request)

    if refresh_jwtb:
        return refresh_jwtb

    raise api_error_case_to_exception(unauthorized_service_error_case)



ProvideWebServiceRefreshAuthDep = Annotated[
    WebRefreshJwtBundle,
    Depends(provide_web_service_refresh_auth)
]
