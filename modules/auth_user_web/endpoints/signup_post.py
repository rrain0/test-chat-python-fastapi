from fastapi import status, APIRouter
from fastapi import Request, Response

from core.api_error.utils import api_error_cases_add_to_openapi_responses_examples
from modules.auth_user.actions.add_new_user import add_new_user
from modules.auth_user.api_model.to_signup_with_validation import BackApiUserToSignupWithValidation
from shared.backend.modules.auth_user.api_errors.username_exists import username_exists_error_case
from modules.session_user_web.actions.create import commit_create_web_session
from shared.backend.modules.auth_user_web.api_model.logged_in import BackApiWebUserLoggedIn
from shared.utils.fastapi_postgress.fastapi_postgress import PostgresDep
from modules.user.mappers.pg_to_back_api_user import pg_to_back_api_user
from modules.auth_service_web.token_store.refresh_token import add_web_refresh_token
from shared.utils.fastapi_rediss.fastapi_rediss import RedisDep

from shared.utils.fastapis.get_client_ip import get_client_ip
from shared.utils.fastapis.get_client_user_agent_str import get_client_user_agent_str


router_auth_user_web_signup_post = APIRouter(prefix="/api/auth/web/signup")


@router_auth_user_web_signup_post.post(
    path="", 
    status_code=status.HTTP_201_CREATED, 
    response_model=BackApiWebUserLoggedIn,
    responses=api_error_cases_add_to_openapi_responses_examples(
        username_exists_error_case,
    ),
)
async def auth_user_web_signup_post(
        user_to_signup: BackApiUserToSignupWithValidation,
        request: Request,
        response: Response,
        postgres: PostgresDep,
        redis: RedisDep,
):
    pg_user = await add_new_user(
        username=user_to_signup.username,
        pwd=user_to_signup.pwd,
        postgres=postgres,
    )

    # Create user session and save into Postgres permanently
    (
        access_token_str,
        access_token,
        refresh_token_str,
        refresh_token,
    ) = await commit_create_web_session(
        user_id=pg_user.id,
        user_username=pg_user.username,
        user_ip=get_client_ip(request),
        user_agent_str=get_client_user_agent_str(request),
        postgres=postgres,
        redis=redis.client,
    )

    # Add refresh token to response as a cookie
    add_web_refresh_token(response, refresh_token_str, refresh_token.expires_at)
    return BackApiWebUserLoggedIn(
        access_token=access_token_str,
        user=pg_to_back_api_user(pg_user)
    )
