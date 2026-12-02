from contextlib import AsyncExitStack
from typing import Awaitable, Callable

from shared.utils.rediss.redis_client import AsyncRedisClient
from shared.utils.rediss.watchdog_lock import redis_watchdog_lock


AsyncCallback = Callable[[], Awaitable[None]]


class MyAsyncRedisSession:
    def __init__(self, client: AsyncRedisClient):
        self.client = client
        self._exit_stack = AsyncExitStack()
        self._on_error_callbacks: list[AsyncCallback] = []
        self._is_ready = False

    async def lock(
        self,
        key: str,
        on_error: AsyncCallback | None = None,
    ) -> None:
        """
        Acquires a lock and holds it until redis.ready() is called
        or the HTTP request finishes.
        """
        if self._is_ready:
            raise RuntimeError("Cannot acquire new locks after redis.ready() has been called")

        if on_error:
            self._on_error_callbacks.append(on_error)

        # Enter the lock context manager and keep it open in the exit stack
        await self._exit_stack.enter_async_context(
            redis_watchdog_lock(key=key, redis=self.client, on_error=on_error)
        )

    def add_on_error(self, callback: AsyncCallback) -> None:
        """Registers a cache cleanup callback even if the lock was already acquired earlier."""
        self._on_error_callbacks.append(callback)

    async def ready(self) -> None:
        """Confirms data consistency and immediately releases all held locks."""
        self._is_ready = True
        self._on_error_callbacks.clear()
        await self._exit_stack.aclose()

    async def _finalize(self) -> None:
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
            await self._exit_stack.aclose()
