from uuid import UUID

from sqlmodel import select
from modules.session_user_web.postgres.tables.web_session import PgWebSession
from shared.utils.postgress.postgres_session import AppPostgres


async def pg_get_web_session_by_id(
        id: UUID,
        postgres: AppPostgres,
) -> PgWebSession | None:
    return (await postgres.exec(select(PgWebSession).where(PgWebSession.id == id))).first()
