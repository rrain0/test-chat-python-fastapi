import contextlib
from contextlib import asynccontextmanager
import anyio
from collections.abc import Awaitable, Callable
from typing import Any
import inspect

from shared.utils.rediss.redis_client import AppRedisClient


class RedisLockLostError(Exception):
    """Raised when the background watchdog fails to extend the Redis lock."""
    pass



@asynccontextmanager
async def redis_watchdog_lock(
    key: str,
    redis: AppRedisClient,
    on_error: Callable[[], Awaitable[Any] | Any] | None = None,
    acquire_timeout: float = 11.0,
    renew_interval: float = 1.0,
    timeout: float = 3.0,
):
    key = f'lock:{key}'

    lock = redis.lock(
        name=key,

        sleep=0.2, # interval to check lock while trying to acquire lock
        blocking=True, # wait for lock to be available or time runs out while trying to acquire lock
        blocking_timeout=acquire_timeout, # maximum amount of time to wait while trying to acquire lock

        timeout=timeout, # lock will be released after timeout if not extended
    )

    # Task for lock extending (only extending, not creating or releasing)
    async def _watchdog():
        while True:
            await anyio.sleep(renew_interval)
            try:
                # Resets TTL back to timeout seconds
                # Raises an error if lock expired or was lost
                extended = await lock.extend(timeout, replace_ttl=True)
                if not extended:
                    raise RuntimeError(f"Redis lock.extend() returned False for lock '{key}'")
            # asyncio.CancelledError does not inherit from Exception, but from BaseException
            except Exception as ex:
                raise RedisLockLostError(f"Redis lock was lost. Lock key: '{key}'") from ex



    if not await lock.acquire():
        raise TimeoutError(f"Could not acquire lock '{key}' within {acquire_timeout} seconds")


    try:

        try:
            async with anyio.create_task_group() as tg:
                tg.start_soon(_watchdog)
                try:
                    yield lock
                finally:
                    # Stop the watchdog when the yielded block finishes normally or with an error
                    tg.cancel_scope.cancel()
        # Prioritize RedisLockLostError if both watchdog and yielded block failed at the exact same tick
        except* RedisLockLostError as eg:
            raise eg.exceptions[0] from None
        except* Exception as eg:
            raise eg.exceptions[0] from None

    # On any error action, typically provided to clear cache in midstate
    except BaseException:
        if on_error is not None:
            # Shield cleanup so outer cancellation or RedisLockLostError doesn't abort cache clearing
            with anyio.CancelScope(shield=True):
                with contextlib.suppress(Exception):
                    result = on_error()
                    if inspect.isawaitable(result):
                        await result
        raise

    finally:
        # Shield release so an outer cancellation still cleans up the Redis lock.
        # Safe even if the lock was lost: redis-py release() checks ownership token via Lua.
        with anyio.CancelScope(shield=True):
            with contextlib.suppress(Exception):
                await lock.release()
