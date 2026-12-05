from fastapi import Request

from core.api_error.utils import api_error_case_to_exception
from modules.auth_service_tg_bot.jwt_access.decode import decode_tg_bot_access_jwt_raw
from modules.auth_service_tg_bot.token_store.access_token import get_tg_bot_access_token
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.backend.modules.auth_service_tg_bot.jwt_access.token import TgBotAccessJwtBundle


# Checks token expiration
def check_tg_bot_service_auth(
        request: Request
) -> TgBotAccessJwtBundle | None:
    access_jwt_raw = get_tg_bot_access_token(request)
    if not access_jwt_raw:
        return None

    try: access_jwtb = decode_tg_bot_access_jwt_raw(access_jwt_raw)
    except Exception as ex:
        raise api_error_case_to_exception(unauthorized_service_error_case) from ex

    return access_jwtb
