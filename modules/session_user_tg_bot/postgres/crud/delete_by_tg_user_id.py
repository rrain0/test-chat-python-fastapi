from sqlmodel import delete

from modules.session_user_tg_bot.postgres.tables.tg_bot_session import PgTgBotSession

from shared.utils.postgress.postgres_session import AppPostgres


async def pg_delete_tg_bot_session_by_tg_user_id(
        tg_user_id: int,
        postgres: AppPostgres,
):
    await postgres.exec(delete(PgTgBotSession).where(PgTgBotSession.tg_user_id == tg_user_id))
