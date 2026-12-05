from fastapi import status, APIRouter, Request, Response

from core.api_error.utils import api_error_cases_add_to_openapi_responses_examples
from modules.auth_service_web.providers.provide_web_service_refresh_auth import ProvideWebServiceRefreshAuthDep
from shared.utils.fastapi_postgress.fastapi_postgress import AppPostgresDep
from modules.session_user_web.usecases.refresh import refresh_web_session_usecase
from modules.auth_service_web.token_store.refresh_token import add_web_refresh_token
from shared.backend.modules.auth_user.api_errors.unauthorized_user import unauthorized_user_error_case
from shared.backend.modules.auth_user_web.api_model.refreshed import BackApiAuthWebRefreshed
from shared.utils.fastapi_rediss.fastapi_rediss import AppRedisDep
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
        refresh_jwtb: ProvideWebServiceRefreshAuthDep,
        request: Request,
        response: Response,
        postgres: AppPostgresDep,
        redis: AppRedisDep,
):
    next_access_jwtb, next_refresh_jwtb = await refresh_web_session_usecase(
        refresh_jwtb=refresh_jwtb,
        user_ip=get_client_ip(request),
        user_agent_str=get_client_user_agent_str(request),
        postgres=postgres,
        redis=redis,
    )

    add_web_refresh_token(
        response,
        next_refresh_jwtb.raw,
        next_refresh_jwtb.p.expires_at,
    )
    return BackApiAuthWebRefreshed(
        access_token=next_access_jwtb.raw,
    )
