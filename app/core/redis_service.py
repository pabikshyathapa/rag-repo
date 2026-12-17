
import os
from functools import lru_cache

import redis
from dotenv import load_dotenv


load_dotenv()


@lru_cache(maxsize=1)
def get_redis_client() -> redis.Redis:

    redis_url = os.getenv("REDIS_URL")

    if not redis_url:
        raise ValueError(
            "REDIS_URL is missing from the .env file."
        )

    client = redis.Redis.from_url(
        redis_url,
        decode_responses=True
    )

    return client


def check_redis_connection() -> bool:

    client = get_redis_client()

    return client.ping()
