from uuid import UUID

from pydantic import BaseModel

from modules.auth_service_web.jwt_access.token import WebAccessJwtBundle


class WebUserAuth(BaseModel):
    session_id: UUID
    user_id: UUID
    web_access_jwtb: WebAccessJwtBundle
