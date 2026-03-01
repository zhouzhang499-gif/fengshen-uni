from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from app.models.profile import CharacterProfile

class GameStateRepository(ABC):
    @abstractmethod
    async def save_snapshot(self, device_id: str, profile: CharacterProfile) -> None:
        """保存状态快照"""
        pass

    @abstractmethod
    async def rollback(self, device_id: str) -> Optional[dict]:
        """弹出最新状态并返回上一个状态，如果没有则返回 None"""
        pass

    @abstractmethod
    async def get_current_snapshot(self, device_id: str) -> Optional[dict]:
        """获取最新的状态快照，但不弹出栈"""
        pass


    @abstractmethod
    async def clear_state(self, device_id: str) -> None:
        """清空指定设备的状态数据"""
        pass

    @abstractmethod
    async def cleanup_stale(self, timeout_seconds: int = 1800) -> None:
        """清理超时过期数据"""
        pass
