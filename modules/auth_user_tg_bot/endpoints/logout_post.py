from fastapi import status, APIRouter

from shared.utils.fastapi_postgress.fastapi_postgress import AppPostgresDep
from modules.auth_user_tg_bot.providers.provide_tg_bot_user_auth import ProvideTgBotUserAuthDep
from modules.session_user_tg_bot.usecases.remove import remove_tg_bot_session_usecase
from shared.utils.fastapi_rediss.fastapi_rediss import AppRedisDep

router_auth_user_tg_bot_logout_post = APIRouter(prefix="/api/auth/tg-bot/logout")


@router_auth_user_tg_bot_logout_post.post(
    path="",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
async def auth_user_tg_bot_logout(
        tg_bot_user_auth: ProvideTgBotUserAuthDep,
        postgres: AppPostgresDep,
        redis: AppRedisDep,
):
    await remove_tg_bot_session_usecase(
        tg_user_id=tg_bot_user_auth.tg_user_id,
        postgres=postgres,
        redis=redis,
    )
