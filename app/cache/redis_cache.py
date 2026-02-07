import json
from typing import Optional
from app.cache.redis_client import redis_client


def redis_get(key: str) -> Optional[dict]:
    """
    Fetch value from Redis by key.

    Returns:
    - dict (if found)
    - None (if key does not exist or error)
    """
    try:
        value = redis_client.get(key)
        if value is None:
            return None

        return json.loads(value)

    except Exception as e:
        # Redis failure should NEVER break main flow
        print(f"[REDIS GET ERROR] key={key}, error={e}")
        return None


def redis_set(key: str, value: dict, ttl: int) -> None:
    """
    Store value in Redis with TTL.

    Args:
    - key: Redis key
    - value: dict (will be JSON serialized)
    - ttl: time-to-live in seconds
    """
    try:
        redis_client.setex(
            key,
            ttl,
            json.dumps(value)
        )

    except Exception as e:
        # Fail silently – caching is optional
        print(f"[REDIS SET ERROR] key={key}, error={e}")
