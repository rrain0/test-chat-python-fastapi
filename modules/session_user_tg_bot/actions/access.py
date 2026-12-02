from modules.auth_user.api_errors.create_unauthorized_user_exception import create_unauthorized_user_exception
from modules.session_user_tg_bot.actions.remove import remove_rd_tg_bot_session, remove_tg_bot_session
from modules.session_user_tg_bot.mappers.pg_to_rd_tg_bot_session import pg_to_rd_tg_bot_session
from modules.session_user_tg_bot.postgres.repo.get_by_tg_user_id import pg_get_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.entity.tg_bot_session import RdTgBotSession
from modules.session_user_tg_bot.redis.key.by_tg_user_id import rd_key_tg_bot_session_by_tg_user_id
from modules.session_user_tg_bot.redis.repo.session import rd_get_tg_bot_session, rd_set_tg_bot_session
from shared.backend.modules.session_service_tg_bot.jwt_access.token import TgBotAccessToken
from shared.utils.datetimes.now import now
from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgres
from shared.utils.fastapi_rediss.fastapi_rediss import AsyncRedis
from shared.utils.rediss.watchdog_lock import redis_watchdog_lock



#TODO repeated task to write access time from redis to postgres

async def commit_access_tg_bot_session(
        access_token: TgBotAccessToken,
        postgres: AsyncPostgres,
        redis: AsyncRedis,
) -> RdTgBotSession:
    async with redis_watchdog_lock(
        rd_key_tg_bot_session_by_tg_user_id(access_token.tg_user_id),
        redis,
        on_error=lambda: remove_rd_tg_bot_session(
            tg_user_id=access_token.tg_user_id,
            redis=redis,
        ),
    ):
        rd_tg_bot_session = await rd_get_tg_bot_session(
            tg_user_id=access_token.tg_user_id,
            redis=redis,
        )

        # Cache the session from db
        if not rd_tg_bot_session:
            pg_tg_bot_session = await pg_get_tg_bot_session_by_tg_user_id(
            tg_user_id=access_token.tg_user_id,
                postgres=postgres,
            )
            if pg_tg_bot_session: rd_tg_bot_session = pg_to_rd_tg_bot_session(pg_tg_bot_session)

        # Check if session exists
        if not rd_tg_bot_session:
            raise create_unauthorized_user_exception()

        last_active_at = now()

        # TODO add repeated task to check and remove expired postgres sessions

        # Check if session expired
        if rd_tg_bot_session.session_expires_at < last_active_at:
            # Remove expired session
            await remove_tg_bot_session(
            tg_user_id=access_token.tg_user_id,
                postgres=postgres,
                redis=redis,
            )
            await postgres.commit()
            raise create_unauthorized_user_exception()



        # Update current session and save only to redis
        rd_tg_bot_session.last_active_at = last_active_at

        await rd_set_tg_bot_session(
            session=rd_tg_bot_session,
            redis=redis,
        )

        return rd_tg_bot_session
