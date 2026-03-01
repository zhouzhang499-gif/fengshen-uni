import os
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import DEEPSEEK_API_KEY
from app.core.logger import logger
from app.routers import websocket, game
from app.services.ai_service import init_ai_client, close_ai_client
from app.services.connection import manager

# 从环境变量读取允许的域名，开发环境默认 *
ALLOWED_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Fengshen Backend Starting...")
    if not DEEPSEEK_API_KEY:
        logger.warning("⚠️ DEEPSEEK_API_KEY not set!")
    
    await init_ai_client()
    
    # Start Heartbeat Cleanup
    cleanup_task = asyncio.create_task(manager.cleanup_task())
    
    yield
    
    # Shutdown
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        pass
        
    await close_ai_client()
    logger.info("👋 Fengshen Backend Shutting down...")

app = FastAPI(title="Fengshen AI RPG", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(websocket.router)
app.include_router(game.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
