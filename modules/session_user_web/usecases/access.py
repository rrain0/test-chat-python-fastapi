from modules.auth_service_web.jwt_access.token import WebAccessJwtBundle
from modules.auth_user.api_errors.create_unauthorized_user_exception import create_unauthorized_user_exception
from modules.session_user_web.mappers.pg_to_rd_web_session import pg_to_rd_web_session
from modules.session_user_web.postgres.crud.get_by_id_by_user_id import pg_get_web_session_by_id_by_user_id
from modules.session_user_web.redis.entity.web_session import RdWebSession
from modules.session_user_web.redis.batch.all import rd_get_web_session_batch, rd_delete_web_session_batch
from modules.session_user_web.redis.crud.grace import rd_set_grace_web_session
from modules.session_user_web.redis.crud.prev import rd_delete_prev_web_session
from modules.session_user_web.redis.crud.current import rd_set_current_web_session
from modules.session_user_web.redis.lock_keys.by_user_id_session_id import rd_key_web_session_by_user_id_session_id
from modules.session_user_web.storage.batch.delete import stor_delete_web_session_batch
from shared.utils.datetimes.now import now
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


# TODO add repeated task to check and remove expired postgres sessions

async def access_web_session_usecase(
        access_jwtb: WebAccessJwtBundle,
        user_ip: str | None,
        user_agent_str: str | None,
        postgres: AppPostgres,
        redis: AppRedis,
) -> RdWebSession:
    await redis.lock(
        key=rd_key_web_session_by_user_id_session_id(
            access_jwtb.p.user_id,
            access_jwtb.p.session_id
        ),
        on_error=lambda: rd_delete_web_session_batch(
            user_id=access_jwtb.p.user_id,
            session_id=access_jwtb.p.session_id,
            redis=redis.client,
        ),
    )

    (
        rd_web_session,
        rd_prev_web_session,
        rd_grace_web_session,
    ) = await rd_get_web_session_batch(
        user_id=access_jwtb.p.user_id,
        session_id=access_jwtb.p.session_id,
        redis=redis.client,
    )

    # Cache the session from db
    if not rd_web_session:
        pg_web_session = await pg_get_web_session_by_id_by_user_id(
            id=access_jwtb.p.session_id,
            user_id=access_jwtb.p.user_id,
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
            user_id=access_jwtb.p.user_id,
            session_id=access_jwtb.p.session_id,
            postgres=postgres,
            redis=redis.client,
        )
        await postgres.commit()
        await redis.ready()
        raise create_unauthorized_user_exception()

    access_rt_id = access_jwtb.p.refresh_token_id
    curr_rt_id = rd_web_session.refresh_token_id
    prev_rt_id = rd_prev_web_session.refresh_token_id if rd_prev_web_session else None
    grace_rt_id = rd_grace_web_session.refresh_token_id if rd_grace_web_session else None

    # Check if refresh token is active
    if access_rt_id not in (curr_rt_id, prev_rt_id, grace_rt_id):
        # Suspicious activity detected - performing session removal
        await stor_delete_web_session_batch(
            user_id=access_jwtb.p.user_id,
            session_id=access_jwtb.p.session_id,
            postgres=postgres,
            redis=redis.client,
        )
        await postgres.commit()
        await redis.ready()
        raise create_unauthorized_user_exception()

    # Check token expiration
    if access_jwtb.p.expires_at < last_active_at:
        await redis.ready()
        raise create_unauthorized_user_exception()



    # Check if using current refresh token
    if access_rt_id == curr_rt_id:
        # Update current session and save only to redis
        rd_web_session.last_active_at = last_active_at
        rd_web_session.last_active_at_ip = user_ip
        rd_web_session.last_active_at_device = user_agent_str

        await rd_set_current_web_session(
            session=rd_web_session,
            redis=redis.client,
        )

        # Move prev web session to grace
        if rd_prev_web_session:
            await rd_set_grace_web_session(
                rd_prev_web_session,
                grace_start_at=last_active_at,
                redis=redis.client,
            )
            await rd_delete_prev_web_session(
                user_id=access_jwtb.p.user_id,
                session_id=access_jwtb.p.session_id,
                redis=redis.client,
            )

        await redis.ready()
        return rd_web_session



    # Check if using prev or grace refresh token
    if access_rt_id in (prev_rt_id, grace_rt_id):
        # Update current session (not prev and not grace session) and save only to redis
        rd_web_session.last_active_at = last_active_at
        rd_web_session.last_active_at_ip = user_ip
        rd_web_session.last_active_at_device = user_agent_str

        await rd_set_current_web_session(
            session=rd_web_session,
            redis=redis.client,
        )

        await redis.ready()
        return rd_web_session



    # Runtime unreachable
    raise create_unauthorized_user_exception()
