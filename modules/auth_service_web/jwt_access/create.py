from datetime import datetime
from uuid import UUID

import jwt

from core.config.env import WEB_ACCESS_TOKEN_LIFETIME, WEB_ACCESS_TOKEN_SECRET
from modules.auth_service_web.jwt_access.token import WebAccessJwtPayload, WebAccessJwtBundle
from shared.backend.core.jwt.jwt_bundle import JwtBundle


def create_web_access_jwt_bundle(
        id: UUID,
        session_id: UUID,
        refresh_token_id: UUID,
        created_at: datetime,
        user_id: UUID,
        user_username: str,
) -> WebAccessJwtBundle:
    lifetime = WEB_ACCESS_TOKEN_LIFETIME
    expires_at = created_at + lifetime

    payload = WebAccessJwtPayload(
        type="WebAccessToken",
        id=id,
        created_at=created_at,
        expires_at=expires_at,
        session_id=session_id,
        refresh_token_id=refresh_token_id,
        user_id=user_id,
        user_username=user_username,
    )

    raw = jwt.encode(
        payload=payload.model_dump(),
        key=WEB_ACCESS_TOKEN_SECRET,
        algorithm="HS256"
    )

    raw = f"web_{raw}"

    return JwtBundle(raw, payload)
