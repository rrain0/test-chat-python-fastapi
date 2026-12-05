from typing import Callable, Awaitable

AsyncCb = Callable[[], Awaitable[None]]
