from fastapi import status, APIRouter

from core.api_error.utils import api_error_cases_add_to_openapi_responses_examples
from modules.auth_service_tg_bot.providers.provide_tg_bot_service_auth import ProvideTgBotServiceAuthDep
from modules.auth_user.actions.add_new_user import add_new_user
from modules.auth_user.api_model.to_signup_with_validation import BackApiUserToSignupWithValidation
from modules.session_user_tg_bot.actions.create import commit_create_tg_bot_session
from shared.backend.modules.auth_user.api_errors.username_exists import username_exists_error_case
from shared.backend.modules.auth_user_tg_bot.api_model.logged_in import BackApiTgBotUserLoggedIn
from shared.utils.fastapi_postgress.fastapi_postgress import PostgresDep
from modules.user.mappers.pg_to_back_api_user import pg_to_back_api_user
from shared.utils.fastapi_rediss.fastapi_rediss import RedisDep


router_auth_user_tg_bot_signup_post = APIRouter(prefix="/api/auth/tg-bot/signup")


@router_auth_user_tg_bot_signup_post.post(
    path="", 
    status_code=status.HTTP_201_CREATED, 
    response_model=BackApiTgBotUserLoggedIn,
    responses=api_error_cases_add_to_openapi_responses_examples(
        username_exists_error_case,
    ),
)
async def auth_user_tg_bot_signup_post(
        user_to_signup: BackApiUserToSignupWithValidation,
        tg_bot_access_token: ProvideTgBotServiceAuthDep,
        postgres: PostgresDep,
        redis: RedisDep,
):
    pg_user = await add_new_user(
        username=user_to_signup.username,
        pwd=user_to_signup.pwd,
        postgres=postgres,
    )

    # Create user session and save into Postgres permanently
    await commit_create_tg_bot_session(
        user_id=pg_user.id,
        tg_user_id=tg_bot_access_token.tg_user_id,
        postgres=postgres,
        redis=redis.client,
    )

    return BackApiTgBotUserLoggedIn(
        user=pg_to_back_api_user(pg_user)
    )
