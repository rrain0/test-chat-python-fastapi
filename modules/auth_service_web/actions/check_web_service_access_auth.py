from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from modules.auth_service_web.jwt_access.decode import decode_web_access_jwt_raw
from modules.auth_service_web.jwt_access.token import WebAccessJwtBundle
from modules.auth_service_web.token_store.access_token import get_web_access_token
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case


# Does not check token expiration to detect session compromise later
def check_web_service_access_auth(
        request: Request
) -> WebAccessJwtBundle | None:
    access_jwt_raw = get_web_access_token(request)
    if not access_jwt_raw:
        return None

    try: access_jwtb = decode_web_access_jwt_raw(access_jwt_raw)
    except Exception as ex:
        raise api_error_case_to_exception(unauthorized_service_error_case) from ex

    return access_jwtb
