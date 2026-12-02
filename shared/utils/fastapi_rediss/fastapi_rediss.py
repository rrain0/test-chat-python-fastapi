from typing import Annotated, AsyncGenerator

from fastapi import Depends
from redis_fastapi import AsyncRedisDep

from shared.utils.rediss.my_redis_session import MyAsyncRedisSession


async def get_my_async_redis_session(
        redis: AsyncRedisDep
) -> AsyncGenerator[MyAsyncRedisSession, None]:
    session = MyAsyncRedisSession(redis)
    try:
        yield session
    finally:
        await session._finalize()


# Full names
MyAsyncRedisSessionDep = Annotated[
    MyAsyncRedisSession,
    Depends(get_my_async_redis_session),
]
IsolatedMyAsyncRedisSessionDep = Annotated[
    MyAsyncRedisSession,
    Depends(get_my_async_redis_session, use_cache=False),
]


# Short names
RedisDep = MyAsyncRedisSessionDep
IsolatedRedisDep = IsolatedMyAsyncRedisSessionDep
