from uuid import uuid7, UUID

from modules.session_user_tg_bot.mappers.pg_to_rd_tg_bot_session import pg_to_rd_tg_bot_session
from modules.session_user_tg_bot.postgres.repo.upsert_by_tg_user_id import pg_upsert_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.postgres.tables.tg_bot_session import PgTgBotSession, PgTgBotSessionUpdate
from modules.session_user_tg_bot.redis.repo.session import rd_set_tg_bot_session
from shared.utils.datetimes.duration import duration
from shared.utils.datetimes.now import now
from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgres
from shared.utils.fastapi_rediss.fastapi_rediss import AsyncRedis


async def commit_create_tg_bot_session(
        user_id: UUID,
        tg_user_id: int,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
):
    at = now()
    session_expires_at = at + duration("2y")

    pg_session = await pg_upsert_tg_bot_session_by_tg_user_id(
        pg_tg_bot_session=PgTgBotSession(
            id=uuid7(),
            created_at=at,
            updated_at=at,
            session_expires_at=session_expires_at,
            user_id=user_id,
            tg_user_id=tg_user_id,
            last_active_at=at,
        ),
        pg_tg_bot_session_update=PgTgBotSessionUpdate(
            updated_at=at,
            session_expires_at=session_expires_at,
            last_active_at=at,
        ),
        postgres=postgres,
    )

    await postgres.commit()

    rd_session = pg_to_rd_tg_bot_session(pg_session)

    await rd_set_tg_bot_session(rd_session, redis)
