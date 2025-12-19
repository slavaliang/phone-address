from redis.asyncio import Redis
from .config import settings


redis_client: Redis | None = None


async def get_redis() -> Redis:
    assert redis_client is not None, "Redis client is not initialized"
    return redis_client


async def init_redis() -> None:
    global redis_client
    redis_client = Redis.from_url(settings.redis_url, decode_responses=True)


async def close_redis() -> None:
    global redis_client
    if redis_client is not None:
        await redis_client.close()
        redis_client = None
