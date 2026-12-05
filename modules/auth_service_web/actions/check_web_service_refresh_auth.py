from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from modules.auth_service_web.jwt_refresh.decode import decode_web_refresh_jwt_raw
from modules.auth_service_web.jwt_refresh.token import WebRefreshJwtBundle
from modules.auth_service_web.token_store.refresh_token import get_web_refresh_token
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case


# Does not check token expiration to detect session compromise later
def check_web_service_refresh_auth(
        request: Request
) -> WebRefreshJwtBundle | None:
    refresh_jwt_raw = get_web_refresh_token(request)
    if not refresh_jwt_raw:
        return None

    try: refresh_jwtb = decode_web_refresh_jwt_raw(refresh_jwt_raw)
    except Exception as ex:
        raise api_error_case_to_exception(unauthorized_service_error_case) from ex

    return refresh_jwtb
