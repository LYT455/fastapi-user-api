import redis
import logging
from redis.backoff import NoBackoff
from redis.retry import Retry

logger = logging.getLogger(__name__)

# 超时之外必须关掉默认重试，否则 redis-py 8.x 会重试 3 次 + 指数退避，
# 2 秒的超时会被放大成 25 秒以上，接口照样卡死
redis_client = redis.Redis(
    host='127.0.0.1',
    port=6379,
    db=0,
    decode_responses=True,
    socket_timeout=2,
    socket_connect_timeout=2,
    retry=Retry(NoBackoff(), 0),
    health_check_interval=30
)


def get_redis():
    return redis_client
