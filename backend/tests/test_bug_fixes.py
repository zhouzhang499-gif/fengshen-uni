import unittest
from unittest.mock import AsyncMock, MagicMock
import sys
import os

# Ensure backend/app is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.chat_handler import ChatHandler
from app.models.profile import CharacterProfile

class TestBugFixes(unittest.TestCase):
    def setUp(self):
        self.mock_manager = MagicMock()
        self.mock_manager.send_json = AsyncMock()
        self.mock_manager.get_lock = MagicMock()
        
        # Mock Lock Context Manager
        self.mock_lock = MagicMock()
        self.mock_lock.__aenter__ = AsyncMock(return_value=None)
        self.mock_lock.__aexit__ = AsyncMock(return_value=None)
        self.mock_manager.get_lock.return_value = self.mock_lock
        
        self.device_id = "test_device_bugs"
        self.handler = ChatHandler(self.device_id, self.mock_manager)

    def test_handle_cmd_crash_recovery(self):
        """[BUG-1/4] Test that _handle_cmd sends 'complete' even if logic crashes"""
        
        # Simulate logic crash inside apply (or even before it)
        # Here we mock logic.apply to raise Exception
        self.handler.logic.apply = MagicMock(side_effect=ValueError("Simulated CMD Crash"))
        
        data = {
            "type": "cmd",
            "content": "equip",
            "payload": "BadItem",
            "profile": {"name": "Test"}
        }
        
        import asyncio
        async def run():
            await self.handler._handle_cmd(data)
            
        try:
            asyncio.run(run())
        except Exception:
            pass # Should be caught inside _handle_cmd actually? No, _handle_cmd catches Exception.
            
        # Verify complete sent
        calls = self.mock_manager.send_json.call_args_list
        complete_sent = any(c[0][1].get("type") == "complete" for c in calls)
        self.assertTrue(complete_sent, "Fix Failed: 'complete' signal NOT sent after CMD crash")
        
        # Verify error log sent
        error_sent = any(c[0][1].get("type") == "error" for c in calls)
        self.assertTrue(error_sent, "Should send error message to user on crash")

if __name__ == '__main__':
    unittest.main()
