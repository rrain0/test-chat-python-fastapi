from fastapi import status, APIRouter, Request, Response

from core.api_error.utils import api_error_cases_add_to_openapi_responses_examples
from shared.utils.fastapi_postgress.fastapi_postgress import PostgresDep
from modules.auth_user.api_errors.create_unauthorized_user_exception import create_unauthorized_user_exception
from modules.session_user_web.actions.refresh import commit_refresh_web_session
from modules.auth_service_web.token_store.refresh_token import get_web_refresh_token, add_web_refresh_token
from shared.backend.modules.auth_user.api_errors.unauthorized_user import unauthorized_user_error_case
from shared.backend.modules.auth_user_web.api_model.refreshed import BackApiAuthWebRefreshed
from shared.utils.fastapi_rediss.fastapi_rediss import RedisDep
from shared.utils.fastapis.get_client_ip import get_client_ip
from shared.utils.fastapis.get_client_user_agent_str import get_client_user_agent_str


router_auth_user_web_refresh = APIRouter(prefix="/api/auth/web/refresh")


@router_auth_user_web_refresh.post(
    path="",
    status_code=status.HTTP_200_OK,
    response_model=BackApiAuthWebRefreshed,
    responses=api_error_cases_add_to_openapi_responses_examples(
        unauthorized_user_error_case,
    ),
)
async def auth_user_web_refresh_post(
        request: Request,
        response: Response,
        postgres: PostgresDep,
        redis: RedisDep,
):
    refresh_token_str = get_web_refresh_token(request)
    if not refresh_token_str:
        raise create_unauthorized_user_exception()

    (
        new_access_token_str,
        new_access_token,
        new_refresh_token_str,
        new_refresh_token,
    ) = await commit_refresh_web_session(
        refresh_token_str=refresh_token_str,
        user_ip=get_client_ip(request),
        user_agent_str=get_client_user_agent_str(request),
        postgres=postgres,
        redis=redis.client,
    )

    add_web_refresh_token(response, new_refresh_token_str, new_refresh_token.expires_at)
    return BackApiAuthWebRefreshed(
        access_token=new_access_token_str,
    )
