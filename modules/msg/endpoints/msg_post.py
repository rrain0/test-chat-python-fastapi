from fastapi import status, APIRouter

from core.postgres.setup import AsyncPostgresDep
from modules.auth_user.providers.provide_user_auth import ProvideUserAuthDep
from shared.backend.modules.msg.api_model.msg_text import BackApiMsgText


router_msg_post = APIRouter(prefix="/api/msg")


responses = { }



@router_msg_post.post(
    path="",
    status_code=status.HTTP_200_OK,
    response_model=None,
    responses=responses,
)
async def msg_post(
        msg_text: BackApiMsgText,
        user_auth: ProvideUserAuthDep,
        postgres: AsyncPostgresDep,
):
    print("MSG_POST", msg_text)

    return None
