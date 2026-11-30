import redis

print("正在尝试连接 Docker 中的真实 Redis...")

# 连接本地 6379 端口，真实 Redis 不需要 decode_responses 的模拟参数
redis_client = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)

# 验证一下有没有连上
try:
    redis_client.ping()
    print("✅ 成功连接到真实的 Redis 服务！")
except Exception as e:
    print(f"❌ Redis 连接失败: {e}")