from uuid import UUID

from pydantic import BaseModel

from shared.backend.modules.auth_service_tg_bot.jwt_access.token import TgBotAccessJwtBundle


class TgBotUserAuth(BaseModel):
    session_id: UUID
    user_id: UUID
    tg_user_id: int
    tg_bot_access_jwtb: TgBotAccessJwtBundle
