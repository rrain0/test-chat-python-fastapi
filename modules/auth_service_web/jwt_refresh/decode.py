import jwt

from core.config.env import WEB_REFRESH_TOKEN_SECRET
from modules.auth_service_web.jwt_refresh.token import WebRefreshJwtPayload, WebRefreshJwtBundle
from shared.backend.core.jwt.jwt_bundle import JwtBundle


def decode_web_refresh_jwt_raw(jwt_raw: str) -> WebRefreshJwtBundle:
    payload_dict = jwt.decode(
        jwt=jwt_raw[len("web_"):],
        key=WEB_REFRESH_TOKEN_SECRET,
        algorithms=["HS256"],
        options={
            "verify_signature": True,    # Ensure the signature is valid
            "verify_exp": False,         # Turn off the expiration check
            "require": ["exp"],          # Raise an error if the token has no "exp" claim at all
        }
    )

    try: payload = WebRefreshJwtPayload.model_validate(payload_dict)
    except:
        raise jwt.InvalidTokenError

    if payload.type != "WebRefreshToken":
        raise jwt.InvalidTokenError

    return JwtBundle(jwt_raw, payload)
