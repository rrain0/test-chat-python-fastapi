from pydantic import field_validator
from pydantic_core import PydanticCustomError

from shared.backend.modules.auth_user.api_model.to_signup import BackApiUserToSignup
from shared.backend.modules.user.validators.user_to_signup_pwd import validate_user_to_signup_pwd
from shared.backend.modules.user.validators.user_to_signup_username import validate_user_to_signup_username


class BackApiUserToSignupWithValidation(BackApiUserToSignup):
    @field_validator("username", mode="after")
    @classmethod
    def validate_username_field(cls, v: str) -> str:
        try:
            validate_user_to_signup_username(v)
        except ValueError as ex:
            raise PydanticCustomError("invalid_username", str(ex))
        return v

    @field_validator("pwd", mode="after")
    @classmethod
    def validate_pwd_field(cls, v: str) -> str:
        try:
            validate_user_to_signup_pwd(v)
        except ValueError as ex:
            raise PydanticCustomError("invalid_password", str(ex))
        return v
