from sqlmodel import select

from modules.user.postgres.tables.user import PgUser
from shared.utils.postgress.postgres_session import AppPostgres


async def pg_get_user_by_username(
        username: str,
        postgres: AppPostgres,
) -> PgUser | None:
    return (await postgres.exec(select(PgUser).where(PgUser.username == username))).first()
