import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

# Ensure backend/app is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.chat_handler import ChatHandler
from app.models.profile import CharacterProfile

class TestChatHandler(unittest.TestCase):
    def setUp(self):
        self.mock_manager = MagicMock()
        self.mock_manager.update_activity = MagicMock()
        self.mock_manager.send_json = AsyncMock()
        self.mock_manager.get_lock = MagicMock()
        
        # Mock Lock Context Manager
        self.mock_lock = MagicMock()
        self.mock_lock.locked.return_value = False
        self.mock_lock.__aenter__ = AsyncMock(return_value=None)
        self.mock_lock.__aexit__ = AsyncMock(return_value=None)
        self.mock_manager.get_lock.return_value = self.mock_lock
        
        self.device_id = "test_device_001"
        self.handler = ChatHandler(self.device_id, self.mock_manager)

    async def async_test(self, coro):
        await coro

    def test_handle_ping(self):
        async def run():
            await self.handler.handle_message({"type": "ping"})
            # Verify activity updated
            self.mock_manager.update_activity.assert_called_with(self.device_id)
            # Verify pong sent
            self.mock_manager.send_json.assert_called_with(self.device_id, {"type": "pong"})
        
        import asyncio
        asyncio.run(run())

    @patch('app.services.chat_handler.call_deepseek_stream')
    @patch('app.services.chat_handler.build_system_prompt')
    def test_handle_action_success(self, mock_build_prompt, mock_stream):
        # Setup Logging
        import logging
        logging.basicConfig(level=logging.INFO)
        
        # Mock Dependencies
        mock_build_prompt.return_value = "System Prompt"
        
        # Mock AI Stream
        async def stream_generator(*args, **kwargs):
            yield "故事开始..."
            yield "<data>"
            yield '{"stat_changes": {"physique": 1}, "suggestions": [{"text": "S1"}]}'
            yield "</data>"
        
        mock_stream.return_value = stream_generator()

        payload = {
            "type": "action",
            "content": "Action 1",
            "profile": {
                "name": "Test", 
                "stats": {"physique": 10, "wisdom": 10, "luck": 10, "charisma": 10},
                "realm": "凡人", "inventory": []
            },
            "history": []
        }

        async def run():
            try:
                await self.handler.handle_message(payload)
            except Exception as e:
                print(f"Handler Exception: {e}")
                import traceback
                traceback.print_exc()
            
            # Verify Activity
            self.mock_manager.update_activity.assert_called()
            
            # 获取所有 send_json 调用记录
            calls = self.mock_manager.send_json.call_args_list
            
            # Check for token
            token_call = next((c for c in calls if c[0][1].get("type") == "token"), None)
            self.assertIsNotNone(token_call, "Token message not found in calls")
            self.assertEqual(token_call[0][1]["content"], "故事开始...")
            
            # Check for update
            update_call = next((c for c in calls if c[0][1].get("type") == "update"), None)
            self.assertIsNotNone(update_call, "Update message not found in calls")
            state = update_call[0][1]["state_update"]
            # self.assertEqual(state["hp"], 95) # Removed
            # Check stat update instead
             # Note: logic might not apply stat update to profile obj in mock, but state_update should have it if logic parsed it?
            # game_logic populates stat_up list from stat_changes
            self.assertIn("stat_up", state)
            self.assertEqual(state["stat_up"][0]["stat"], "physique")

    def test_rate_limit(self):
        # 1. First call - Success
        async def run():
            self.handler.last_action_time = 0
            await self.handler.handle_message({"type": "action", "content": "Ok", "profile": {}, "history": []})
            # Should proceed (check lock or activity update)
            self.mock_manager.update_activity.assert_called()
            
            # Reset mocks
            self.mock_manager.send_json.reset_mock()
            
            # 2. Second call - Immediate - Fail
            await self.handler.handle_message({"type": "action", "content": "Fast", "profile": {}, "history": []})
            
            # Verify error sent
            calls = self.mock_manager.send_json.call_args_list
            error_call = next((c for c in calls if c[0][1].get("type") == "error"), None)
            self.assertIsNotNone(error_call)
            self.assertIn("太快", error_call[0][1]["message"])

        import asyncio
        asyncio.run(run())

    def test_input_validation(self):
        async def run():
            # 1. Too long
            long_content = "a" * 501
            await self.handler.handle_message({"type": "action", "content": long_content, "profile": {}, "history": []})
            
            calls = self.mock_manager.send_json.call_args_list
            error_call = next((c for c in calls if c[0][1].get("type") == "error"), None)
            
            self.assertIsNotNone(error_call)
            self.assertIn("过长", error_call[0][1]["message"])
            
            self.mock_manager.send_json.reset_mock()
            
            # Reset rate limit for next test step
            self.handler.last_action_time = 0
            
            # 2. Empty
            await self.handler.handle_message({"type": "action", "content": "", "profile": {}, "history": []})
            calls = self.mock_manager.send_json.call_args_list
            error_call = next((c for c in calls if c[0][1].get("type") == "error"), None)
            self.assertIsNotNone(error_call)
            self.assertIn("校验失败", error_call[0][1]["message"])

        import asyncio
        asyncio.run(run())

    def test_handle_restart(self):
        """测试重启消息处理"""
        async def run():
            # [BUG-A1 Fix] Mock 新的 repo.clear_state 异步方法
            mock_repo = MagicMock()
            mock_repo.clear_state = AsyncMock()
            self.mock_manager.repo = mock_repo
            await self.handler.handle_message({"type": "restart"})
            self.mock_manager.update_activity.assert_called()
            mock_repo.clear_state.assert_called_once_with(self.device_id)
        import asyncio
        asyncio.run(run())

if __name__ == '__main__':
    unittest.main()
