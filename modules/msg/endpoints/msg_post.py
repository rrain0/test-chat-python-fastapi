from uuid import uuid7

from fastapi import status, APIRouter

from shared.utils.fastapi_postgress.fastapi_postgress import AppPostgresDep
from modules.auth_user.providers.provide_user_auth import ProvideUserAuthDep
from modules.chat.actions.ensure_single_chat_of_single_user import ensure_single_chat_of_single_user
from modules.msg.mappers.pg_to_back_api_sent_msg_text import pg_to_back_api_sent_msg_text
from modules.msg.postgres.tables.msg import PgMsg
from shared.backend.modules.msg.api_model.sent import BackApiMsgTextSent
from shared.backend.modules.msg.api_model.to_send import BackApiMsgTextToSend
from shared.utils.datetimes.now import now

router_msg_post = APIRouter(prefix="/api/msg")


@router_msg_post.post(
    path="",
    status_code=status.HTTP_200_OK,
    response_model=BackApiMsgTextSent,
)
async def msg_post(
        msg_to_send: BackApiMsgTextToSend,
        user_auth: ProvideUserAuthDep,
        postgres: AppPostgresDep,
):
    chat = await ensure_single_chat_of_single_user(user_auth.user_id, postgres)

    pg_msg = PgMsg(
        id=uuid7(),
        chat_id=chat.id,
        sent_by_user_id=user_auth.user_id,
        sent_at=now(),
        text_content=msg_to_send.text_content,
    )

    postgres.add(pg_msg)

    await postgres.commit()

    await postgres.refresh(pg_msg)

    return pg_to_back_api_sent_msg_text(pg_msg)
