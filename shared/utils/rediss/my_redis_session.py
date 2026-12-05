from contextlib import AsyncExitStack, asynccontextmanager
from typing import AsyncGenerator

from shared.utils.rediss.redis_client import AsyncRedisClient
from shared.utils.rediss.watchdog_lock import redis_watchdog_lock
from shared.utils.typess.typess import AsyncCb


# Manages lock lifecycle with reentrant key tracking.
class MyAsyncRedisSession:
    def __init__(self, client: AsyncRedisClient):
        self.client = client
        self._exit_stack = AsyncExitStack()
        self._on_error_callbacks: list[AsyncCb] = []
        self._locked_keys: set[str] = set()
        self._is_ready = False

    async def lock(
        self,
        key: str,
        on_error: AsyncCb | None = None,
    ) -> None:
        """
        Acquires a lock and holds it until redis.ready() is called
        or the HTTP request finishes. Reentrant within the same session.
        """
        if self._is_ready:
            raise RuntimeError(
                "MyAsyncRedisSession: "
                "Cannot acquire new locks after ready() has been called"
            )

        if on_error:
            self._on_error_callbacks.append(on_error)

        if key in self._locked_keys:
            return

        # Enter the lock context manager and keep it open in the exit stack
        await self._exit_stack.enter_async_context(
            redis_watchdog_lock(key=key, redis=self.client, on_error=on_error)
        )
        self._locked_keys.add(key)

    def add_on_error(self, callback: AsyncCb) -> None:
        """Registers a cache cleanup callback even if the lock was already acquired earlier."""
        self._on_error_callbacks.append(callback)

    async def ready(self) -> None:
        """Confirms data consistency and immediately releases all held locks."""
        self._is_ready = True
        self._on_error_callbacks.clear()
        try:
            await self._exit_stack.aclose()
        finally:
            self._locked_keys.clear()

    async def finalize(self) -> None:
        """Automatically invoked when the request lifecycle ends."""
        try:
            if not self._is_ready:
                # Execute rollback callbacks in reverse order (LIFO) while locks are STILL HELD
                for callback in reversed(self._on_error_callbacks):
                    try:
                        await callback()
                    except Exception:
                        # Log cleanup failure without interrupting the loop
                        # to ensure all locks are eventually released
                        pass
        finally:
            self._on_error_callbacks.clear()
            try:
                await self._exit_stack.aclose()
            finally:
                self._locked_keys.clear()



@asynccontextmanager
async def create_my_async_redis_session(
    client: AsyncRedisClient,
) -> AsyncGenerator[MyAsyncRedisSession, None]:
    """Context manager that manages the lifecycle of MyAsyncRedisSession."""
    session = MyAsyncRedisSession(client)
    try:
        yield session
    finally:
        await session.finalize()
