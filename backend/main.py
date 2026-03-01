"""
道友请留步模拟器 - WebSocket Backend
支持微信/抖音小程序 + Web 三端互通
"""

import os
import logging
from typing import Set, Dict, Any, List
import random
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from starlette.responses import JSONResponse
from dotenv import load_dotenv

from app.core.logger import logger
from app.core.config import DEEPSEEK_API_KEY, TALENTS
from app.core.security import global_limiter
from app.services.connection import manager
from app.services.chat_handler import ChatHandler

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI 生命周期：启动时创建连接池，关闭时释放"""
    from app.services.ai_service import init_ai_client, close_ai_client
    await init_ai_client()
    # Start cleanup task for Zombie websockets
    cleanup_task = asyncio.create_task(manager.cleanup_task())
    yield
    cleanup_task.cancel()
    await close_ai_client()
    logger.info("Application shutdown complete.")

# ============ FastAPI App ============
app = FastAPI(title="FengShen V2", lifespan=lifespan)

# 从环境变量读取可信任的允许域名，多个用小写逗号分隔
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8080").split(",")
logger.info(f"🛡️ CORS Allowed Origins: {ALLOWED_ORIGINS}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],  # 不允许直接放行所有
    allow_headers=["Authorization", "Content-Type"],
)

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # 排出 websocket 协议
    if request.url.path.startswith("/ws"):
        return await call_next(request)
        
    # 获取客户端 IP，考虑了反向代理头部
    forwarded = request.headers.get("X-Forwarded-For")
    client_ip = forwarded.split(",")[0] if forwarded else request.client.host
    
    if not global_limiter.is_allowed(client_ip):
        logger.warning(f"🚨 Rate limit exceeded for IP: {client_ip}")
        return JSONResponse(status_code=429, content={"detail": "Too Many Requests"})
        
    return await call_next(request)

@app.get("/talents/draw")
def draw_talents(count: int = 3):
    """抽取天赋，保证不重复 (洗牌算法防死循环)"""
    probs = {"SSR": 0.05, "SR": 0.25, "R": 0.70}
    result = []
    seen_names: set = set()
    
    # 构建所有天赋的扁平池并打乱，以此防止请求数目超过卡池总数导致的死循环
    flat_pool = []
    for rarity, talents in TALENTS.items():
        for t in talents:
            flat_pool.append({"rarity": rarity, **t})
    random.shuffle(flat_pool)
    
    # 抽取逻辑（带权重，如果抽不到，或者卡池空了就顺延）
    max_attempts = count * 5
    attempts = 0
    
    while len(result) < count and attempts < max_attempts and len(seen_names) < len(flat_pool):
        attempts += 1
        r = random.random()
        target_rarity = "R"
        if r < probs["SSR"]: target_rarity = "SSR"
        elif r < probs["SSR"] + probs["SR"]: target_rarity = "SR"
        
        candidates = [t for t in flat_pool if t["rarity"] == target_rarity and t["name"] not in seen_names]
        
        if not candidates:
            candidates = [t for t in flat_pool if t["name"] not in seen_names]
            
        if candidates:
            talent = candidates[0]
            seen_names.add(talent["name"])
            result.append(talent.copy())
            
    return {"talents": result}

@app.websocket("/ws/game/{device_id}")
async def websocket_endpoint(websocket: WebSocket, device_id: str):
    logger.info(f"[{device_id}] 尝试连接...")
    try:
        await manager.connect(websocket, device_id)
        logger.info(f"[{device_id}] 连接成功，初始化 ChatHandler")
        chat_handler = ChatHandler(device_id, manager)
    except Exception as e:
        logger.error(f"[{device_id}] 连接被拒绝: {e}")
        return

    try:
        while True:
            # 接收消息
            logger.debug(f"[{device_id}] 等待消息...")
            data = await websocket.receive_json()
            
            # 使用提取出的 Handler 处理请求
            await chat_handler.handle_message(data)

    except WebSocketDisconnect as e:
        logger.info(f"[{device_id}] 断开连接: code={e.code}")
        manager.disconnect(device_id)
    except Exception as e:
        logger.error(f"[{device_id}] 未预期异常: {e}", exc_info=True)
        manager.disconnect(device_id)

# ============ Static Files (Release Mode) ============
if os.path.exists("web"):
    logger.info("Serving static files from 'web' directory")
    app.mount("/", StaticFiles(directory="web", html=True), name="static")
else:
    logger.warning("'web' directory not found. Static files disabled.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
