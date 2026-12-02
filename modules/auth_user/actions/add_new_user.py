from uuid import uuid7

from core.api_error.utils import api_error_case_to_exception
from core.pwd_hash.pwd_hash import hash_pwd_athread
from modules.user.postgres.repo.exists_by_username import pg_user_exists_by_username
from modules.user.postgres.tables.user import PgUser
from shared.backend.modules.auth_user.api_errors.username_exists import username_exists_error_case
from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgres


async def add_new_user(
        username: str,
        pwd: str,
        postgres: AsyncPostgres,
) -> PgUser:
    # Check whether user with this username already exists
    pg_user_exists = await pg_user_exists_by_username(username, postgres)
    if pg_user_exists:
        raise api_error_case_to_exception(username_exists_error_case)

    # Hash the password
    hashed_pwd = await hash_pwd_athread(pwd)

    # Create database model instance
    pg_user = PgUser(
        id=uuid7(),
        username=username,
        pwd_hash=hashed_pwd,
    )

    # Save into FastAPI
    postgres.add(pg_user)

    # Save into Postgres transaction
    await postgres.flush()

    return pg_user