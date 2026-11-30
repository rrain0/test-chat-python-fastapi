from modules.msg.postgres.tables.msg import PgMsg
from shared.backend.modules.msg.api_model.sent import BackApiMsgTextSent


def pg_to_back_api_sent_msg_text(msg: PgMsg):
    return BackApiMsgTextSent(
        id=msg.id,
        chat_id=msg.chat_id,
        sent_at=msg.sent_at,
        text_content=msg.text_content,
    )
