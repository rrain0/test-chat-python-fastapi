from fastapi import status, APIRouter, Response
from redis_fastapi import AsyncRedisDep

from core.postgres.setup import AsyncPostgresDep
from modules.auth_service_web.token_store.refresh_token import delete_web_refresh_token
from modules.session_user_web.actions.remove import commit_remove_web_session
from modules.auth_user.providers.provide_user_auth import ProvideUserAuthDep


router_auth_user_web_logout_post = APIRouter(prefix="/api/auth/web/logout")


@router_auth_user_web_logout_post.post(
    path="",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
async def auth_user_web_logout(
        user_auth: ProvideUserAuthDep,
        response: Response,
        postgres: AsyncPostgresDep,
        redis: AsyncRedisDep,
):
    await commit_remove_web_session(
        user_id=user_auth.user_id,
        session_id=user_auth.session_id,
        postgres=postgres,
        redis=redis,
    )
    delete_web_refresh_token(response)
