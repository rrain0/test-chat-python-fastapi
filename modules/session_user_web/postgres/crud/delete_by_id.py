from uuid import UUID

from sqlmodel import delete
from modules.session_user_web.postgres.tables.web_session import PgWebSession
from shared.utils.postgress.postgres_session import AppPostgres


async def pg_delete_web_session_by_id(
        id: UUID,
        postgres: AppPostgres,
):
    await postgres.exec(delete(PgWebSession).where(PgWebSession.id == id))
