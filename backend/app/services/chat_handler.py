from typing import Optional, Dict, Any

from app.core.logger import logger
from app.services.connection import ConnectionManager
from app.services.ai_service import call_deepseek_stream, build_system_prompt
from app.services.game_logic import GameLogicEngine
from app.models.profile import CharacterProfile, Item
from app.utils.parser import ResponseParser

import time
from pydantic import ValidationError
from app.models.payloads import ActionPayload

class ChatHandler:
    def __init__(self, device_id: str, manager: ConnectionManager):
        self.device_id = device_id
        self.manager = manager
        self.last_action_time = 0.0
        self.logic = GameLogicEngine(device_id)  # 委托游戏逻辑给独立引擎

    async def handle_message(self, data: Dict[str, Any]):
        self.manager.update_activity(self.device_id)
        msg_type = data.get("type")
        
        if msg_type == "ping":
            await self._handle_ping()
        elif msg_type == "restart":
            await self._handle_restart()
        elif msg_type == "rollback":
            await self._handle_rollback()
        elif msg_type == "action":
            await self._handle_action(data)
        elif msg_type == "cmd":
            await self._handle_cmd(data)
        else:
            logger.warning(f"[{self.device_id}] Unknown message type: {msg_type}")

    async def _handle_ping(self):
        await self.manager.send_json(self.device_id, {"type": "pong"})

    async def _handle_restart(self):
        lock = self.manager.get_lock(self.device_id)
        async with lock:
            logger.info(f"[{self.device_id}] Restarting game, clearing state")
            # [BUG-A1 Fix] 使用 Repository 抽象层清除状态，而非直接访问已废弃的属性
            await self.manager.repo.clear_state(self.device_id)

    async def _handle_rollback(self):
        lock = self.manager.get_lock(self.device_id)
        async with lock:
            prev_state = await self.manager.rollback(self.device_id)
            if prev_state:
                logger.info(f"[{self.device_id}] Performing rollback")
                await self.manager.send_json(self.device_id, {
                    "type": "init_state",
                    "profile": prev_state
                })
                # Send success signal to frontend to clear logs
                await self.manager.send_json(self.device_id, {"type": "rollback_success", "profile": prev_state})
            else:
                await self.manager.send_json(self.device_id, {
                    "type": "token",
                    "content": "\n[系统提示] 岁月长河已至尽头，无法回头了..."
                })
                await self.manager.send_json(self.device_id, {"type": "complete"})

    async def _handle_cmd(self, data: Dict[str, Any]):
        """处理前端 UI 指令（如装备/卸装）"""
        lock = self.manager.get_lock(self.device_id)
        async with lock:
            try:
                cmd = data.get("content")
                payload = data.get("payload")
                profile_data = data.get("profile", {})

                try:
                    profile = CharacterProfile(**profile_data)
                except Exception as e:
                    logger.error(f"[{self.device_id}] CMD profile parse error: {e}")
                    await self.send_error("角色数据异常")
                    return

                final_state: Dict[str, Any] = {}

                if cmd == "equip":
                    final_state["equip_item"] = payload
                elif cmd == "unequip":
                    final_state["unequip_item"] = payload
                else:
                    await self.send_error(f"未知指令: {cmd}")
                    return

                # 委托给 GameLogicEngine 处理
                self.logic.apply(profile, final_state)

                # 发送完整装备和背包状态供前端同步
                final_state["equipped_sync"] = [item.model_dump() for item in profile.equipped]
                final_state["inventory_sync"] = [item.model_dump() for item in profile.inventory]

                await self.manager.send_json(self.device_id, {
                    "type": "update",
                    "state_update": final_state
                })
            except Exception as e:
                logger.error(f"[{self.device_id}] CMD processing failed: {e}")
                await self.send_error("指令执行异常")
            finally:
                await self.manager.send_json(self.device_id, {"type": "complete"})

    async def _handle_action(self, data: Dict[str, Any]):
        # 1. Rate Limiting (0.5s interval)
        now = time.time()
        if now - self.last_action_time < 0.5:
            await self.send_error("操作太快了，请慢一点~")
            return
        self.last_action_time = now

        lock = self.manager.get_lock(self.device_id)
        if lock.locked():
             await self.send_error("正在推衍天机中，请稍候...")
             return 
            
        async with lock:
            # 2. Input Validation
            try:
                payload = ActionPayload(**data)
            except ValidationError as e:
                err = e.errors()[0]
                error_msg = err.get("msg", "输入无效")
                # Handle "String should have at most 500 characters"
                if err.get("type") == "string_too_long" or "at most" in error_msg:
                    error_msg = "输入内容过长 (最大500字)"
                await self.send_error(f"输入校验失败: {error_msg}")
                return

            user_input = payload.content
            profile_data = payload.profile
            history = payload.history
            
            logger.info(f"[{self.device_id}] Action: {user_input}")
            
            # 3. Parse Profile
            try:
                profile = CharacterProfile(**profile_data)
                await self.manager.save_snapshot(self.device_id, profile)
                profile.interaction_count += 1
            except Exception as e:
                logger.error(f"[{self.device_id}] Profile parse error: {e}")
                await self.send_error("角色数据异常")
                return

            # 4. Build Prompt
            sys_prompt = build_system_prompt(profile)
            
            # 5. Call AI & Stream
            await self._stream_ai_response(sys_prompt, history, user_input, profile)

    async def _stream_ai_response(self, sys_prompt: str, history: list, user_input: str, profile: CharacterProfile):
        logger.info(f"[{self.device_id}] Requesting DeepSeek API...")
        full_resp = ""
        is_data_phase = False
        stream_error = False

        try:
            async for chunk in call_deepseek_stream(sys_prompt, history, user_input):
                # [Stability] 保持连接活跃
                self.manager.update_activity(self.device_id)

                if chunk.startswith("[系统错误"):
                    await self.send_error(chunk)
                    stream_error = True
                    return
                
                full_resp += chunk
                
                if not is_data_phase:
                    data_idx = chunk.find("<data>")
                    if data_idx != -1:
                        is_data_phase = True
                        if data_idx > 0:
                            await self.send_token(chunk[:data_idx])
                        await self.manager.send_json(self.device_id, {"type": "analyzing"})
                        logger.info(f"[{self.device_id}] Narrative finished, analyzing data...")
                    else:
                        await self.send_token(chunk)
                else:
                    pass
        except Exception as e:
            logger.error(f"[{self.device_id}] Stream error: {e}")
            await self.send_error("[系统错误: AI 回复中断，请重试]")
            stream_error = True
        finally:
            # [Stability] 无论成功或失败，必须发送 complete 信号，防止前端永久卡在 loading
            if stream_error:
                await self.manager.send_json(self.device_id, {"type": "complete"})
        
        if stream_error:
            return
        
        logger.info(f"[{self.device_id}] Stream complete. Length: {len(full_resp)}")
        
        # 4. Parse & Update State
        await self._process_state_update(full_resp, profile)

    async def _process_state_update(self, full_resp: str, profile: CharacterProfile):
        try:
            # Use new ResponseParser
            final_state = ResponseParser.extract_json(full_resp)
            
            # [P2-#16] 过滤未知字段
            if final_state:
                final_state = ResponseParser.sanitize(final_state)
            
            # Fallback if parser failed (or empty) but we need to advance time/logic
            if not final_state:
                final_state = {}
                self.logic.apply_heuristic_fallback(full_resp, final_state)

            # 委托给 GameLogicEngine 处理所有状态变更 (包括 stats/interaction_count 同步)
            self.logic.apply(profile, final_state)

            # Fail-safe: Ensure suggestions exist
            if not final_state.get("suggestions"):
                logger.warning(f"[{self.device_id}] AI未生成建议，启用默认选项")
                final_state["suggestions"] = [
                    {"text": "继续推演", "desc": "顺其自然，静观其变"},
                    {"text": "整理思绪", "desc": "查看当前状态与记忆"},
                ]

            # Send Update
            await self.manager.send_json(self.device_id, {
                "type": "update",
                "state_update": final_state,
                "suggestions": final_state.get("suggestions", [])
            })
        except Exception as e:
            logger.error(f"[{self.device_id}] State update failed: {e}")
            await self.send_error("系统状态同步异常，但游戏已保存。")
        finally:
            # Complete - MUST be sent to unfreeze frontend
            await self.manager.send_json(self.device_id, {"type": "complete"})

    # 注: _apply_game_logic 和 _apply_heuristic_fallback 已提取至
    # app.services.game_logic.GameLogicEngine，通过 self.logic 调用

    async def send_token(self, content: str):
        await self.manager.send_json(self.device_id, {
            "type": "token",
            "content": content
        })

    async def send_error(self, message: str):
        await self.manager.send_json(self.device_id, {
            "type": "error",
            "message": message
        })
