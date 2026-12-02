from sqlmodel import select

from modules.session_user_tg_bot.postgres.tables.tg_bot_session import PgTgBotSession
from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgres


async def pg_get_tg_bot_session_by_tg_user_id(
        tg_user_id: int,
        postgres: AsyncPostgres,
) -> PgTgBotSession | None:
    return (await postgres.exec(
        select(PgTgBotSession).where(PgTgBotSession.tg_user_id == tg_user_id)
    )).first()
