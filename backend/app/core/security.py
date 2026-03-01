import os
import time
import collections
from typing import Dict

# ============ Rate Limiting 防刷 ============
# 简单的内存基于 IP 的限流。商业化可考虑替换为 redis-based 限流
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", 20))  # 默认 20次
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", 60))      # 默认 60秒

class RateLimiter:
    def __init__(self, requests: int, window: int):
        self.requests = requests
        self.window = window
        self.clients: Dict[str, collections.deque] = collections.defaultdict(collections.deque)
        
    def is_allowed(self, client_ip: str) -> bool:
        now = time.time()
        # 清理过期记录
        while self.clients[client_ip] and self.clients[client_ip][0] < now - self.window:
            self.clients[client_ip].popleft()
            
        if len(self.clients[client_ip]) >= self.requests:
            return False
            
        self.clients[client_ip].append(now)
        return True

global_limiter = RateLimiter(RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW)
