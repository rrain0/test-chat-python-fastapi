import jwt

from core.config.env import TG_BOT_ACCESS_TOKEN_SECRET
from shared.backend.core.jwt.jwt_bundle import JwtBundle
from shared.backend.modules.auth_service_tg_bot.jwt_access.token import TgBotAccessJwtPayload, TgBotAccessJwtBundle


def decode_tg_bot_access_jwt_raw(jwt_raw: str) -> TgBotAccessJwtBundle:
    payload_dict = jwt.decode(
        jwt=jwt_raw[len("tg_bot_"):],
        key=TG_BOT_ACCESS_TOKEN_SECRET,
        algorithms=["HS256"],
        options={
            "verify_signature": True,    # Ensure the signature is valid
            "verify_exp": True,          # Turn on / enforce the expiration check
            "require": ["exp"],          # Raise an error if the token has no "exp" claim at all
        }
    )

    try: payload = TgBotAccessJwtPayload.model_validate(payload_dict)
    except:
        raise jwt.InvalidTokenError

    if payload.type != "TgBotAccessToken":
        raise jwt.InvalidTokenError

    return JwtBundle(jwt_raw, payload)
