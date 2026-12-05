from uuid import uuid7

from modules.auth_service_web.jwt_refresh.token import WebRefreshJwtBundle
from modules.auth_user.api_errors.create_unauthorized_user_exception import create_unauthorized_user_exception
from modules.session_user_web.mappers.pg_to_rd_web_session import pg_to_rd_web_session
from modules.auth_service_web.jwt_access.create import create_web_access_jwt_bundle
from modules.auth_service_web.jwt_refresh.create import create_web_refresh_jwt_bundle
from modules.session_user_web.postgres.crud.get_by_id_by_user_id import pg_get_web_session_by_id_by_user_id
from modules.session_user_web.postgres.crud.upsert_by_id import pg_upsert_web_session_by_id
from modules.session_user_web.postgres.tables.web_session import PgWebSession, PgWebSessionUpdate
from modules.session_user_web.redis.batch.all import rd_delete_web_session_batch, rd_get_web_session_batch
from modules.session_user_web.redis.crud.prev import rd_set_prev_web_session
from modules.session_user_web.redis.crud.current import rd_set_current_web_session
from modules.session_user_web.redis.lock_keys.by_user_id_session_id import rd_key_web_session_by_user_id_session_id
from modules.session_user_web.storage.batch.delete import stor_delete_web_session_batch
from shared.utils.datetimes.now import now
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


# TODO add repeated task to check and remove expired postgres sessions

async def refresh_web_session_usecase(
        refresh_jwtb: WebRefreshJwtBundle,
        user_ip: str | None,
        user_agent_str: str | None,
        postgres: AppPostgres,
        redis: AppRedis,
):
    await redis.lock(
        key=rd_key_web_session_by_user_id_session_id(
            refresh_jwtb.p.user_id, refresh_jwtb.p.session_id
        ),
        on_error=lambda: rd_delete_web_session_batch(
            user_id=refresh_jwtb.p.user_id,
            session_id=refresh_jwtb.p.session_id,
            redis=redis.client,
        ),
    )

    (
        rd_web_session,
        rd_prev_web_session,
        rd_grace_web_session,
    ) = await rd_get_web_session_batch(
        user_id=refresh_jwtb.p.user_id,
        session_id=refresh_jwtb.p.session_id,
        redis=redis.client,
    )

    # Cache the session from db
    if not rd_web_session:
        pg_web_session = await pg_get_web_session_by_id_by_user_id(
            id=refresh_jwtb.p.session_id,
            user_id=refresh_jwtb.p.user_id,
            postgres=postgres,
        )
        if pg_web_session: rd_web_session = pg_to_rd_web_session(pg_web_session)

    # Check if session exists
    if not rd_web_session:
        await redis.ready()
        raise create_unauthorized_user_exception()

    last_active_at = now()

    # Check if session expired
    if rd_web_session.refresh_token_expires_at < last_active_at:
        # Remove expired session
        await stor_delete_web_session_batch(
            user_id=refresh_jwtb.p.user_id,
            session_id=refresh_jwtb.p.session_id,
            postgres=postgres,
            redis=redis.client,
        )
        await postgres.commit()
        await redis.ready()
        raise create_unauthorized_user_exception()

    rt_id = refresh_jwtb.p.id
    curr_rt_id = rd_web_session.refresh_token_id
    prev_rt_id = rd_prev_web_session.refresh_token_id if rd_prev_web_session else None
    grace_rt_id = rd_grace_web_session.refresh_token_id if rd_grace_web_session else None

    # Check if refresh token is active
    if rt_id not in (curr_rt_id, prev_rt_id, grace_rt_id):
        # Suspicious activity detected - performing session removal
        await stor_delete_web_session_batch(
            user_id=refresh_jwtb.p.user_id,
            session_id=refresh_jwtb.p.session_id,
            postgres=postgres,
            redis=redis.client,
        )
        await postgres.commit()
        await redis.ready()
        raise create_unauthorized_user_exception()

    # Check token expiration
    if refresh_jwtb.p.expires_at < last_active_at:
        await redis.ready()
        raise create_unauthorized_user_exception()


    # CASE 1
    # Check if using current refresh token and can generate new one
    if rt_id == curr_rt_id and not rd_prev_web_session and not rd_grace_web_session:
        # Create new refresh token
        new_refresh_token_id = uuid7()
        new_refresh_jwtb = create_web_refresh_jwt_bundle(
            id=new_refresh_token_id,
            session_id=refresh_jwtb.p.session_id,
            created_at=last_active_at,
            user_id=refresh_jwtb.p.user_id,
            user_username=refresh_jwtb.p.user_username,
        )

        pg_web_session = PgWebSession(
            id=new_refresh_jwtb.p.session_id,
            created_at=rd_web_session.created_at,
            updated_at=last_active_at,
            refresh_token_id=new_refresh_jwtb.p.id,
            refresh_token_created_at=new_refresh_jwtb.p.created_at,
            refresh_token_expires_at=new_refresh_jwtb.p.expires_at,
            user_id=new_refresh_jwtb.p.user_id,
            last_active_at=last_active_at,
            last_active_at_ip=user_ip,
            last_active_at_device=user_agent_str,
        )

        # Create new access token
        new_access_token_id = uuid7()
        new_access_jwtb = create_web_access_jwt_bundle(
            id=new_access_token_id,
            session_id=new_refresh_jwtb.p.session_id,
            refresh_token_id=new_refresh_jwtb.p.id,
            created_at=last_active_at,
            user_id=new_refresh_jwtb.p.user_id,
            user_username=new_refresh_jwtb.p.user_username,
        )

        await pg_upsert_web_session_by_id(
            pg_web_session=pg_web_session,
            pg_web_session_update=PgWebSessionUpdate(
                updated_at=pg_web_session.updated_at,
                refresh_token_id=pg_web_session.refresh_token_id,
                refresh_token_created_at=pg_web_session.refresh_token_created_at,
                refresh_token_expires_at=pg_web_session.refresh_token_expires_at,
                last_active_at=pg_web_session.last_active_at,
                last_active_at_ip=pg_web_session.last_active_at_ip,
                last_active_at_device=pg_web_session.last_active_at_device,
            ),
            postgres=postgres,
        )
        await postgres.commit()

        # Move web session to prev
        rd_prev_web_session = rd_web_session
        rd_new_web_session = pg_to_rd_web_session(pg_web_session)

        await rd_set_prev_web_session(rd_prev_web_session, redis.client)
        await rd_set_current_web_session(rd_new_web_session, redis.client)

        await redis.ready()
        return new_access_jwtb, new_refresh_jwtb



    # CASE 2
    # Check if using current refresh token and has prev or grace sessions.
    # If has prev or grace session then do not generate new refresh token, generate only new access token
    if rt_id == curr_rt_id and (rd_prev_web_session or rd_grace_web_session):
        # Create new access token
        new_access_token_id = uuid7()
        new_access_jwtb = create_web_access_jwt_bundle(
            id=new_access_token_id,
            session_id=refresh_jwtb.p.session_id,
            refresh_token_id=refresh_jwtb.p.id,
            created_at=last_active_at,
            user_id=refresh_jwtb.p.user_id,
            user_username=refresh_jwtb.p.user_username,
        )

        # Update current session (not prev and not grace session) and save only to redis
        rd_web_session.last_active_at = last_active_at
        rd_web_session.last_active_at_ip = user_ip
        rd_web_session.last_active_at_device = user_agent_str
        await rd_set_current_web_session(
            session=rd_web_session,
            redis=redis.client,
        )

        await redis.ready()
        return new_access_jwtb, refresh_jwtb




    # CASE 3
    # Check if using prev or grace refresh token
    if rt_id in (prev_rt_id, grace_rt_id):
        # Recreate the same new refresh token
        new_refresh_jwtb = create_web_refresh_jwt_bundle(
            id=rd_web_session.refresh_token_id,
            session_id=rd_web_session.id,
            created_at=rd_web_session.refresh_token_created_at,
            user_id=refresh_jwtb.p.user_id,
            user_username=refresh_jwtb.p.user_username,
        )

        # Create new access token
        new_access_token_id = uuid7()
        new_access_jwtb = create_web_access_jwt_bundle(
            id=new_access_token_id,
            session_id=new_refresh_jwtb.p.session_id,
            refresh_token_id=new_refresh_jwtb.p.id,
            created_at=last_active_at,
            user_id=new_refresh_jwtb.p.user_id,
            user_username=new_refresh_jwtb.p.user_username,
        )

        # Update current session (not prev and not grace session) and save only to redis
        rd_web_session.last_active_at = last_active_at
        rd_web_session.last_active_at_ip = user_ip
        rd_web_session.last_active_at_device = user_agent_str
        await rd_set_current_web_session(
            session=rd_web_session,
            redis=redis.client,
        )

        await redis.ready()
        return new_access_jwtb, new_refresh_jwtb



    # Runtime unreachable
    raise create_unauthorized_user_exception()
