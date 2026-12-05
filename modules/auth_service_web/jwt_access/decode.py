import jwt

from core.config.env import WEB_ACCESS_TOKEN_SECRET
from modules.auth_service_web.jwt_access.token import WebAccessJwtPayload, WebAccessJwtBundle
from shared.backend.core.jwt.jwt_bundle import JwtBundle


def decode_web_access_jwt_raw(jwt_raw: str) -> WebAccessJwtBundle:
    payload_dict = jwt.decode(
        jwt=jwt_raw[len("web_"):],
        key=WEB_ACCESS_TOKEN_SECRET,
        algorithms=["HS256"],
        options={
            "verify_signature": True,    # Ensure the signature is valid
            "verify_exp": False,         # Turn off the expiration check
            "require": ["exp"],          # Raise an error if the token has no "exp" claim at all
        }
    )

    try: payload = WebAccessJwtPayload.model_validate(payload_dict)
    except:
        raise jwt.InvalidTokenError

    if payload.type != "WebAccessToken":
        raise jwt.InvalidTokenError

    return JwtBundle(jwt_raw, payload)
