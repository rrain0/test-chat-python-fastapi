from modules.auth_user.api_errors.create_unauthorized_user_exception import create_unauthorized_user_exception
from modules.session_user_tg_bot.storage.batch.delete import stor_delete_tg_bot_session
from modules.session_user_tg_bot.mappers.pg_to_rd_tg_bot_session import pg_to_rd_tg_bot_session
from modules.session_user_tg_bot.postgres.crud.get_by_tg_user_id import pg_get_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.entity.tg_bot_session import RdTgBotSession
from modules.session_user_tg_bot.redis.lock_keys.by_tg_user_id import rd_key_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.crud.session import rd_get_tg_bot_session, rd_set_tg_bot_session, \
    rd_delete_tg_bot_session
from shared.backend.modules.auth_service_tg_bot.jwt_access.token import TgBotAccessJwtBundle
from shared.utils.datetimes.now import now
from shared.utils.postgress.postgres_session import AppPostgres
from shared.utils.rediss.redis_session import AppRedis


#TODO repeated task to write access time from redis to postgres

async def access_tg_bot_session_usecase(
        access_jwtb: TgBotAccessJwtBundle,
        postgres: AppPostgres,
        redis: AppRedis,
) -> RdTgBotSession:
    await redis.lock(
        key=rd_key_tg_bot_session_by_tg_user_id(access_jwtb.p.tg_user_id),
        on_error=lambda: rd_delete_tg_bot_session(
            tg_user_id=access_jwtb.p.tg_user_id,
            redis=redis.client,
        ),
    )

    rd_tg_bot_session = await rd_get_tg_bot_session(
        tg_user_id=access_jwtb.p.tg_user_id,
        redis=redis.client,
    )

    # Cache the session from db
    if not rd_tg_bot_session:
        pg_tg_bot_session = await pg_get_tg_bot_session_by_tg_user_id(
        tg_user_id=access_jwtb.p.tg_user_id,
            postgres=postgres,
        )
        if pg_tg_bot_session: rd_tg_bot_session = pg_to_rd_tg_bot_session(pg_tg_bot_session)

    # Check if session exists
    if not rd_tg_bot_session:
        await redis.ready()
        raise create_unauthorized_user_exception()

    last_active_at = now()

    # Check if session expired
    if rd_tg_bot_session.session_expires_at < last_active_at:
        # Remove expired session
        await stor_delete_tg_bot_session(
            tg_user_id=access_jwtb.p.tg_user_id,
            postgres=postgres,
            redis=redis.client,
        )
        await postgres.commit()
        await redis.ready()
        raise create_unauthorized_user_exception()



    # Update current session and save only to redis
    rd_tg_bot_session.last_active_at = last_active_at

    await rd_set_tg_bot_session(
        session=rd_tg_bot_session,
        redis=redis.client,
    )

    await redis.ready()
    return rd_tg_bot_session
