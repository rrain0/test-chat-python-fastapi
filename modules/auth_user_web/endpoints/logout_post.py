from fastapi import status, APIRouter, Response
from redis_fastapi import AsyncRedisDep

from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgresDep
from modules.auth_service_web.token_store.refresh_token import delete_web_refresh_token
from modules.auth_user_web.providers.provide_web_user_auth import ProvideWebUserAuthDep
from modules.session_user_web.actions.remove import commit_remove_web_session


router_auth_user_web_logout_post = APIRouter(prefix="/api/auth/web/logout")


@router_auth_user_web_logout_post.post(
    path="",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
async def auth_user_web_logout(
        web_user_auth: ProvideWebUserAuthDep,
        response: Response,
        postgres: AsyncPostgresDep,
        redis: AsyncRedisDep,
):
    await commit_remove_web_session(
        user_id=web_user_auth.user_id,
        session_id=web_user_auth.session_id,
        postgres=postgres,
        redis=redis,
    )
    delete_web_refresh_token(response)
