from fastapi import status, APIRouter, Response
from redis_fastapi import AsyncRedisDep

from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgresDep
from modules.auth_user_tg_bot.providers.provide_tg_bot_user_auth import ProvideTgBotUserAuthDep
from modules.session_user_tg_bot.actions.remove import commit_remove_tg_bot_session


router_auth_user_tg_bot_logout_post = APIRouter(prefix="/api/auth/tg-bot/logout")


@router_auth_user_tg_bot_logout_post.post(
    path="",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
async def auth_user_tg_bot_logout(
        tg_bot_user_auth: ProvideTgBotUserAuthDep,
        postgres: AsyncPostgresDep,
        redis: AsyncRedisDep,
):
    await commit_remove_tg_bot_session(
        tg_user_id=tg_bot_user_auth.tg_user_id,
        postgres=postgres,
        redis=redis,
    )
