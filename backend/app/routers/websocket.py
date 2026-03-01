import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import re

from app.services.connection import manager
from app.services.chat_handler import ChatHandler
from app.core.logger import logger

router = APIRouter()

async def chat_loop(websocket: WebSocket, device_id: str):
    """主游戏循环 (每个连接一个 Task)"""
    handler = ChatHandler(device_id, manager)
    
    try:
        while True:
            # 等待接收消息
            data = await websocket.receive_json()
            
            # 委托给 Handler 处理（单条消息异常不中断连接）
            try:
                await handler.handle_message(data)
            except Exception as msg_err:
                logger.error(f"[{device_id}] 消息处理异常: {msg_err}")
                try:
                    await websocket.send_json({"type": "error", "message": "服务器内部错误，请重试"})
                except Exception:
                    pass  # 发送错误消息也失败说明连接已断，交给外层处理
                    
    except WebSocketDisconnect:
        manager.disconnect(device_id)
        logger.info(f"[{device_id}] 断开连接")
    except Exception as e:
        logger.error(f"[{device_id}] WebSocket Error: {e}")
        # Ensure cleanup if loop crashes
        manager.disconnect(device_id)


@router.websocket("/ws/game/{device_id}")
async def websocket_endpoint(websocket: WebSocket, device_id: str):
    # [B3] Validation
    if not re.match(r'^[a-zA-Z0-9_-]{1,64}$', device_id):
        await websocket.close(code=1008, reason="Invalid Device ID")
        return
        
    await manager.connect(websocket, device_id)
    await chat_loop(websocket, device_id)
