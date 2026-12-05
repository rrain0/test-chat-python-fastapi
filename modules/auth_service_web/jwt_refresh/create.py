from datetime import datetime
from uuid import UUID

import jwt

from core.config.env import WEB_REFRESH_TOKEN_LIFETIME, WEB_REFRESH_TOKEN_SECRET
from modules.auth_service_web.jwt_refresh.token import WebRefreshJwtPayload, WebRefreshJwtBundle
from shared.backend.core.jwt.jwt_bundle import JwtBundle


def create_web_refresh_jwt_bundle(
        id: UUID,
        session_id: UUID,
        created_at: datetime,
        user_id: UUID,
        user_username: str,
) -> WebRefreshJwtBundle:
    lifetime = WEB_REFRESH_TOKEN_LIFETIME
    expires_at = created_at + lifetime

    payload = WebRefreshJwtPayload(
        type="WebRefreshToken",
        id=id,
        created_at=created_at,
        expires_at=expires_at,
        session_id=session_id,
        user_id=user_id,
        user_username=user_username,
    )

    jwt_raw = jwt.encode(
        payload=payload.model_dump(),
        key=WEB_REFRESH_TOKEN_SECRET,
        algorithm="HS256"
    )

    jwt_raw = f"web_{jwt_raw}"

    return JwtBundle(jwt_raw, payload)
