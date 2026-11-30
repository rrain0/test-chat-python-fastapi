from modules.session_user_tg_bot.postgres.tables.tg_bot_session import PgTgBotSession
from modules.session_user_tg_bot.redis.entity.tg_bot_session import RdTgBotSession


def pg_to_rd_tg_bot_session(pg_session: PgTgBotSession) -> RdTgBotSession:
    return RdTgBotSession(
        id=pg_session.id,
        created_at=pg_session.created_at,
        session_expires_at=pg_session.session_expires_at,
        user_id=pg_session.user_id,
        tg_user_id=pg_session.tg_user_id,
        last_active_at=pg_session.last_active_at,
    )
