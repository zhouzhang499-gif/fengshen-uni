import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

# Ensure backend/app is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.chat_handler import ChatHandler
from app.models.profile import CharacterProfile

class TestFreezeFix(unittest.TestCase):
    def setUp(self):
        self.mock_manager = MagicMock()
        self.mock_manager.send_json = AsyncMock()
        self.mock_manager.get_lock = MagicMock()
        
        # Mock Lock Context Manager
        self.mock_lock = MagicMock()
        self.mock_lock.__aenter__ = AsyncMock(return_value=None)
        self.mock_lock.__aexit__ = AsyncMock(return_value=None)
        self.mock_manager.get_lock.return_value = self.mock_lock
        
        self.device_id = "test_device_freeze"
        self.handler = ChatHandler(self.device_id, self.mock_manager)

    def test_process_state_update_crash_recovery(self):
        """Test that 'complete' is sent even if game logic crashes"""
        
        # 1. Mock GameLogicEngine.apply to raise Exception
        self.handler.logic.apply = MagicMock(side_effect=ValueError("Simulated Logic Crash"))
        
        # 2. Prepare Dummy Data
        full_resp = "Some AI text <data>{}</data>"
        profile = CharacterProfile(name="TestUser")
        
        # 3. Run _process_state_update
        import asyncio
        async def run():
            await self.handler._process_state_update(full_resp, profile)
        
        try:
            asyncio.run(run())
        except Exception as e:
            self.fail(f"Should not raise exception out of _process_state_update: {e}")

        # 4. Verify 'complete' message was sent
        # Calls: 1. update (failed? no, send_json awaited inside try?), 2. complete (finally)
        # Actually logic.apply crashes BEFORE send_json(update).
        # So send_json(update) is SKIPPED.
        # But send_json(complete) MUST happen in finally.
        
        calls = self.mock_manager.send_json.call_args_list
        
        # Check if "complete" is in calls
        complete_sent = any(c[0][1].get("type") == "complete" for c in calls)
        self.assertTrue(complete_sent, "CRITICAL: 'complete' message was NOT sent after logic crash!")
        
        # Check if error log was sent (optional but good)
        error_sent = any(c[0][1].get("type") == "error" for c in calls)
        # self.assertTrue(error_sent, "Should send error message to user") 
        # (My implementation calls self.send_error which calls manager.send_json(error))

if __name__ == '__main__':
    unittest.main()
