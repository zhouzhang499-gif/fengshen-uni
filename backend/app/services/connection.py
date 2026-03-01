import asyncio
import time
from typing import Dict, List, Any, Optional
from fastapi import WebSocket
from fastapi.encoders import jsonable_encoder

from app.core.logger import logger
from app.core.config import TALENT_MAP
from app.models.profile import CharacterProfile
from app.repositories import get_repository

class ConnectionManager:
    def __init__(self):
        # 存放活跃连接: device_id -> WebSocket
        self.active_connections: Dict[str, WebSocket] = {}
        # 委托状态存储到 Repository 抽象层
        self.repo = get_repository()
        # 并发锁：防止同一玩家同时处理多个请求
        self.client_locks: Dict[str, asyncio.Lock] = {}
        # 连接级别的最后活跃时间追踪 (Repo 也有 TTL，双保险)
        self.last_activity: Dict[str, float] = {}

    async def connect(self, websocket: WebSocket, device_id: str):
        await websocket.accept()
        # 如果该设备已有连接，先断开旧连接
        if device_id in self.active_connections:
            try:
                await self.active_connections[device_id].close()
            except Exception:
                pass
        self.active_connections[device_id] = websocket
        self.update_activity(device_id)
        
        # 尝试恢复会话
        last_snapshot = await self.repo.get_current_snapshot(device_id)
        if last_snapshot:
            logger.info(f"[{device_id}] 恢复会话，发送最新快照")
            await websocket.send_json(jsonable_encoder({
                "type": "init_state",
                "profile": last_snapshot,
                "talent_map": TALENT_MAP
            }))
        else:
            # 新连接也发送静态数据
            await websocket.send_json(jsonable_encoder({
                "type": "init_state",
                "talent_map": TALENT_MAP
            }))

    def disconnect(self, device_id: str):
        if device_id in self.active_connections:
            del self.active_connections[device_id]
        if device_id in self.last_activity:
            del self.last_activity[device_id]
        # 注意：不再从 connection 断开时抹除状态，交给 Repo 的策略清理 (如 TTL)
        if device_id in self.client_locks:
            del self.client_locks[device_id]

    def update_activity(self, device_id: str):
        """更新最后活跃时间"""
        self.last_activity[device_id] = time.time()

    async def cleanup_task(self):
        """后台任务：清理僵尸连接"""
        logger.info("启动心跳检测任务...")
        while True:
            try:
                await asyncio.sleep(60) # 每60秒检查一次
                now = time.time()
                timeout = 120 # [Stability] 120秒无心跳才断开 (原60s过于激进)
                
                # Create list to avoid modification during iteration
                to_remove = []
                for device_id, last_time in self.last_activity.items():
                    if now - last_time > timeout:
                        to_remove.append(device_id)
                
                for device_id in to_remove:
                    logger.warning(f"[{device_id}] 心跳超时，强制断开")
                    if device_id in self.active_connections:
                        try:
                            await self.active_connections[device_id].close(code=1000)
                        except Exception:
                            pass  # 连接可能已关闭，忽略清理异常
                        del self.active_connections[device_id]
                    
                    if device_id in self.last_activity:
                        del self.last_activity[device_id]

                # 定期通知 Repository 执行内部缓存心跳清理
                await self.repo.cleanup_stale()

            except Exception as e:
                logger.error(f"Heartbeat Cleanup Error: {e}")
                await asyncio.sleep(5)

    def get_lock(self, device_id: str) -> asyncio.Lock:
        """获取指定设备的并发锁"""
        if device_id not in self.client_locks:
            self.client_locks[device_id] = asyncio.Lock()
        return self.client_locks[device_id]

    async def send_json(self, device_id: str, data: dict):
        if device_id in self.active_connections:
            try:
                await self.active_connections[device_id].send_json(jsonable_encoder(data))
            except Exception as e:
                logger.error(f"[{device_id}] 发送失败: {e}")
                # 可能连接已断开，在此处移除？暂不移除，等待 disconnect 回调

    async def save_snapshot(self, device_id: str, profile: Any):
        """保存当前状态快照到 Repository"""
        await self.repo.save_snapshot(device_id, profile)

    async def rollback(self, device_id: str) -> Optional[dict]:
        """从 Repository 回滚到上一个状态"""
        return await self.repo.rollback(device_id)

# Global Instance
manager = ConnectionManager()
