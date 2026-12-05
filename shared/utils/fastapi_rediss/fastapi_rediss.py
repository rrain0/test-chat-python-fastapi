from typing import Annotated, AsyncGenerator

from fastapi import Depends
from redis_fastapi.deps import get_async_redis

from shared.utils.rediss.my_redis_session import MyAsyncRedisSession, create_my_async_redis_session
from shared.utils.rediss.redis_client import AsyncRedisClient


#
# Redis Client
#

# Full names
AsyncRedisClientDep = Annotated[
    AsyncRedisClient,
    Depends(get_async_redis),
]
IsolatedAsyncRedisClientDep = Annotated[
    AsyncRedisClient,
    Depends(get_async_redis, use_cache=False),
]

# Short names
RedisClientDep = AsyncRedisClientDep
IsolatedRedisClientDep = IsolatedAsyncRedisClientDep


#
# Redis Session
#

async def get_my_async_redis_session(
        redis: AsyncRedisClientDep
) -> AsyncGenerator[MyAsyncRedisSession, None]:
    async with create_my_async_redis_session(redis) as session:
        yield session


async def get_isolated_my_async_redis_session(
        redis: IsolatedAsyncRedisClientDep
) -> AsyncGenerator[MyAsyncRedisSession, None]:
    async with create_my_async_redis_session(redis) as session:
        yield session


# Full names
MyAsyncRedisSessionDep = Annotated[
    MyAsyncRedisSession,
    Depends(get_my_async_redis_session),
]
IsolatedMyAsyncRedisSessionDep = Annotated[
    MyAsyncRedisSession,
    Depends(get_isolated_my_async_redis_session, use_cache=False),
]

# Short names
AppRedisDep = MyAsyncRedisSessionDep
IsolatedAppRedisDep = IsolatedMyAsyncRedisSessionDep
