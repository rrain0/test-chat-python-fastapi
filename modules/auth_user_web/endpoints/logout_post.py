from fastapi import status, APIRouter, Response

from shared.utils.fastapi_postgress.fastapi_postgress import AppPostgresDep
from modules.auth_service_web.token_store.refresh_token import delete_web_refresh_token
from modules.auth_user_web.providers.provide_web_user_auth import ProvideWebUserAuthDep
from modules.session_user_web.usecases.remove import remove_web_session_usecase
from shared.utils.fastapi_rediss.fastapi_rediss import AppRedisDep


router_auth_user_web_logout_post = APIRouter(prefix="/api/auth/web/logout")


@router_auth_user_web_logout_post.post(
    path="",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
)
async def auth_user_web_logout(
        web_user_auth: ProvideWebUserAuthDep,
        response: Response,
        postgres: AppPostgresDep,
        redis: AppRedisDep,
):
    await remove_web_session_usecase(
        user_id=web_user_auth.user_id,
        session_id=web_user_auth.session_id,
        postgres=postgres,
        redis=redis,
    )
    delete_web_refresh_token(response)
