import json
from typing import Optional
from redis.asyncio import Redis, from_url
from app.models.profile import CharacterProfile
from .base import GameStateRepository
from app.core.logger import logger

class RedisRepository(GameStateRepository):
    """
    Redis 持久化状态存储实现。支持分布式和高可用。
    使用 Redis List 充当有界栈，保存玩家历史快照。
    """
    def __init__(self, redis_url: str):
        self.redis: Redis = from_url(redis_url, decode_responses=True)
        self.snapshot_prefix = "gs:snap:"
        self.ttl = 3600  # 会话过期时间 (秒) 默认1小时

    async def save_snapshot(self, device_id: str, profile: CharacterProfile) -> None:
        key = f"{self.snapshot_prefix}{device_id}"
        
        data = profile.model_dump() if hasattr(profile, 'model_dump') else profile.dict()
        state_json = json.dumps(data, ensure_ascii=False)
        
        # 将最新状态压入队尾
        await self.redis.rpush(key, state_json)
        
        # 裁剪队列，保留最新的 10 个状态 (LTrim: start, end)
        await self.redis.ltrim(key, -10, -1)
        
        # 刷新过期时间
        await self.redis.expire(key, self.ttl)

    async def rollback(self, device_id: str) -> Optional[dict]:
        key = f"{self.snapshot_prefix}{device_id}"
        
        # 弹出最新状态栈顶
        await self.redis.rpop(key)
        
        # 获取弹栈后的栈顶元素作为上一个状态
        prev_json = await self.redis.lindex(key, -1)
        
        if prev_json:
            await self.redis.expire(key, self.ttl)
            return json.loads(prev_json)
        return None

    async def get_current_snapshot(self, device_id: str) -> Optional[dict]:
        key = f"{self.snapshot_prefix}{device_id}"
        state_json = await self.redis.lindex(key, -1)
        if state_json:
            await self.redis.expire(key, self.ttl)
            return json.loads(state_json)
        return None


    async def clear_state(self, device_id: str) -> None:
        key = f"{self.snapshot_prefix}{device_id}"
        await self.redis.delete(key)

    async def cleanup_stale(self, timeout_seconds: int = 1800) -> None:
        # Redis 自动根据 TTL 处理过期健，无须主动扫描
        # 若需要更精细控制，可在外部实现主动清理任务。
        pass
