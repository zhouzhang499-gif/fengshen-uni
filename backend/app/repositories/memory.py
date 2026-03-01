import time
from typing import Optional, Dict, List
from app.models.profile import CharacterProfile
from .base import GameStateRepository
from app.core.logger import logger

class MemoryRepository(GameStateRepository):
    """
    内存存储实现，作为本地开发或无 Redis 时的兜底方案。
    使用字典列表模拟栈结构。
    """
    def __init__(self):
        self.snapshots: Dict[str, List[dict]] = {}
        self.last_activity: Dict[str, float] = {}

    async def save_snapshot(self, device_id: str, profile: CharacterProfile) -> None:
        if device_id not in self.snapshots:
            self.snapshots[device_id] = []
        
        # 兼容 profile.dict() (Pydantic v1) 和 profile.model_dump() (Pydantic v2)
        data = profile.model_dump() if hasattr(profile, 'model_dump') else profile.dict()
        
        self.snapshots[device_id].append(data)
        
        # 限制历史快照长度为 10
        if len(self.snapshots[device_id]) > 10:
            self.snapshots[device_id].pop(0)
            
        self.last_activity[device_id] = time.time()

    async def rollback(self, device_id: str) -> Optional[dict]:
        if device_id in self.snapshots and self.snapshots[device_id]:
            self.snapshots[device_id].pop()
            if self.snapshots[device_id]:
                self.last_activity[device_id] = time.time()
                return self.snapshots[device_id][-1]
        return None

    async def get_current_snapshot(self, device_id: str) -> Optional[dict]:
        if device_id in self.snapshots and self.snapshots[device_id]:
            self.last_activity[device_id] = time.time()
            return self.snapshots[device_id][-1]
        return None


    async def clear_state(self, device_id: str) -> None:
        if device_id in self.snapshots:
            del self.snapshots[device_id]
        if device_id in self.last_activity:
            del self.last_activity[device_id]

    async def cleanup_stale(self, timeout_seconds: int = 1800) -> None:
        now = time.time()
        stale = [did for did, last in self.last_activity.items() if now - last > timeout_seconds]
        for did in stale:
            await self.clear_state(did)
            logger.info(f"[{did}] MemoryRepository: 清理离线会话数据")
