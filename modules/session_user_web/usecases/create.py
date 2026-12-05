from uuid import uuid7, UUID

from modules.session_user_web.mappers.pg_to_rd_web_session import pg_to_rd_web_session
from modules.auth_service_web.jwt_access.create import create_web_access_jwt_bundle
from modules.auth_service_web.jwt_refresh.create import create_web_refresh_jwt_bundle
from modules.session_user_web.postgres.tables.web_session import PgWebSession
from modules.session_user_web.redis.crud.current import rd_set_current_web_session
from shared.utils.datetimes.now import now
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


async def create_web_session_usecase(
        user_id: UUID,
        user_username: str,
        user_ip: str | None,
        user_agent_str: str | None,
        postgres: AppPostgres,
        redis: AppRedis,
):
    session_id = uuid7()
    session_created_at = now()

    web_refresh_jwtb = create_web_refresh_jwt_bundle(
        id=uuid7(),
        session_id=session_id,
        created_at=session_created_at,
        user_id=user_id,
        user_username=user_username,
    )

    pg_session = PgWebSession(
        id=session_id,
        created_at=session_created_at,
        updated_at=session_created_at,
        refresh_token_id=web_refresh_jwtb.p.id,
        refresh_token_created_at=web_refresh_jwtb.p.created_at,
        refresh_token_expires_at=web_refresh_jwtb.p.expires_at,
        user_id=user_id,
        last_active_at=session_created_at,
        last_active_at_ip=user_ip,
        last_active_at_device=user_agent_str,
    )

    web_access_jwtb = create_web_access_jwt_bundle(
        id=uuid7(),
        session_id=web_refresh_jwtb.p.session_id,
        refresh_token_id=web_refresh_jwtb.p.id,
        created_at=session_created_at,
        user_id=user_id,
        user_username=user_username,
    )

    postgres.add(pg_session)

    await postgres.commit()

    rd_session = pg_to_rd_web_session(pg_session)

    await rd_set_current_web_session(
        session=rd_session,
        redis=redis.client,
    )

    return web_access_jwtb, web_refresh_jwtb
