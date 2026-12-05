from sqlalchemy.dialects.postgresql import insert

from modules.session_user_web.postgres.tables.web_session import PgWebSession, PgWebSessionUpdate
from shared.utils.postgress.postgres_session import AppPostgres


async def pg_upsert_web_session_by_id(
        pg_web_session: PgWebSession,
        pg_web_session_update: PgWebSessionUpdate,
        postgres: AppPostgres,
) -> None:
    # updated_at must be already defined earlier
    statement = insert(PgWebSession).values(**pg_web_session.model_dump())

    statement = statement.on_conflict_do_update(
        index_elements=["id"], # Must be a UNIQUE column or PRIMARY KEY
        set_=pg_web_session_update.model_dump(exclude_unset=True),
    )

    await postgres.exec(statement)
