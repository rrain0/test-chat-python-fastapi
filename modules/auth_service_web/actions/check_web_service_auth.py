from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from modules.auth_service_web.jwt_access.decode import decode_web_access_token
from modules.auth_service_web.jwt_access.token import WebAccessToken
from modules.auth_service_web.token_store.access_token import get_web_access_token
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case


# Does not check token expiration to detect session compromise later
async def check_web_service_auth(request: Request) -> WebAccessToken | None:
    access_token_str = get_web_access_token(request)
    if not access_token_str:
        return None

    try: access_token = decode_web_access_token(access_token_str)
    except Exception as ex:
        raise api_error_case_to_exception(unauthorized_service_error_case) from ex

    return access_token
