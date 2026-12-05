from fastapi import status, APIRouter

from core.api_error.utils import api_error_cases_add_to_openapi_responses_examples
from modules.auth_service_tg_bot.providers.provide_tg_bot_service_auth import ProvideTgBotServiceAuthDep
from modules.session_user_tg_bot.usecases.create import create_tg_bot_session_usecase
from modules.auth_user.actions.verify_user_credentials_to_login import verify_user_credentials_to_login
from modules.user.mappers.pg_to_back_api_user import pg_to_back_api_user
from shared.backend.modules.auth_user.api_errors.invalid_user_credentials import invalid_user_credentials_error_case
from shared.utils.fastapi_postgress.fastapi_postgress import AppPostgresDep

from shared.backend.modules.auth_user_tg_bot.api_model.logged_in import BackApiTgBotUserLoggedIn
from shared.backend.modules.auth_user.api_model.to_login import BackApiUserToLogin
from shared.utils.fastapi_rediss.fastapi_rediss import AppRedisDep

router_auth_user_tg_bot_login_post = APIRouter(prefix="/api/auth/tg-bot/login")


@router_auth_user_tg_bot_login_post.post(
    path="",
    status_code=status.HTTP_200_OK,
    response_model=BackApiTgBotUserLoggedIn,
    responses=api_error_cases_add_to_openapi_responses_examples(
        invalid_user_credentials_error_case,
    ),
)
async def auth_user_tg_bot_login_post(
        user_to_login: BackApiUserToLogin,
        tg_bot_access_jwtb: ProvideTgBotServiceAuthDep,
        postgres: AppPostgresDep,
        redis: AppRedisDep,
):
    pg_user = await verify_user_credentials_to_login(user_to_login.login, user_to_login.pwd, postgres)

    await create_tg_bot_session_usecase(
        user_id=pg_user.id,
        tg_user_id=tg_bot_access_jwtb.payload.tg_user_id,
        postgres=postgres,
        redis=redis,
    )

    return BackApiTgBotUserLoggedIn(
        user=pg_to_back_api_user(pg_user)
    )
