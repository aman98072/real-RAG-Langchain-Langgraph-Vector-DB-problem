import redis
from app.config.env import REDIS_URL

redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses = True,
    socket_connect_timeout = 2,
    socket_timeout = 2
)
