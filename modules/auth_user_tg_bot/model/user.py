from uuid import UUID

from pydantic import BaseModel

from shared.backend.modules.session_service_tg_bot.jwt_access.token import TgBotAccessToken


class TgBotUserAuth(BaseModel):
    session_id: UUID
    user_id: UUID
    tg_user_id: int
    tg_bot_access_token: TgBotAccessToken
