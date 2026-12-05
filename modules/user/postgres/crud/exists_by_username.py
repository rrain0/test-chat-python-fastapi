from sqlmodel import select

from modules.user.postgres.tables.user import PgUser
from shared.utils.postgress.postgres_session import AppPostgres


async def pg_user_exists_by_username(
        username: str,
        postgres: AppPostgres,
) -> bool:
    statement = select(select(PgUser).where(PgUser.username == username).exists())
    return (await postgres.exec(statement)).one()
