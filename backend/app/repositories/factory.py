import os
from app.core.logger import logger
from .base import GameStateRepository
from .memory import MemoryRepository

def get_repository() -> GameStateRepository:
    """
    工厂方法：根据环境变量依赖注入具体的 Repository 实现
    """
    redis_url = os.getenv("REDIS_URL")
    if redis_url:
        try:
            # Lazy import to avoid hard dependency if redis is not installed
            from .redis_repo import RedisRepository
            logger.info(f"Storage Engine: RedisRepository")
            return RedisRepository(redis_url)
        except ImportError:
            logger.error("REDIS_URL is set but `redis` package is not installed. Using MemoryRepository.")
            return MemoryRepository()
    else:
        logger.info("Storage Engine: MemoryRepository (Fallback)")
        return MemoryRepository()
