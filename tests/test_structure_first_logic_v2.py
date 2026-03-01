import sys
import os
import asyncio
import json
import re
from unittest.mock import AsyncMock, MagicMock

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

async def mock_call_deepseek_stream_v2(sys_prompt, history, user_input):
    # Case 1: Normal split
    yield "<da"
    yield "ta>\n"
    yield '{\n  "suggestions": ["攻击", "逃跑"]\n}\n'
    yield "</data>\n"
    yield "描述文本开始..."

async def test_structure_first_logic_v2():
    print("=== Testing Structure First Logic V2 (Buffering) ===")
    
    manager = MagicMock()
    manager.send_json = AsyncMock()
    device_id = "test_device"
    
    sys_prompt = "test"
    history = []
    user_input = "test"
    
    print("Simulating stream processing...")
    
    full_resp = ""
    buffer = ""
    data_parsed = False
    
    sent_messages = []
    async def capture_send_json(client_id, data):
        sent_messages.append(data)
    manager.send_json.side_effect = capture_send_json

    async for chunk in mock_call_deepseek_stream_v2(sys_prompt, history, user_input):
        full_resp += chunk
        
        if not data_parsed:
            buffer += chunk
            match = re.search(r'<data>(.*?)</data>', buffer, re.DOTALL)
            if match:
                json_str = match.group(1).strip()
                try:
                    repaired = json_str + '}' * (json_str.count('{') - json_str.count('}')) + ']' * (json_str.count('[') - json_str.count(']'))
                    final_state = json.loads(repaired)
                    data_parsed = True
                    print(f"[{device_id}] ⚡ Structure First: Data block parsed!")
                    
                    if "suggestions" in final_state:
                        await manager.send_json(device_id, {
                            "type": "update",
                            "suggestions": final_state["suggestions"]
                        })
                except Exception as e:
                    print(f"[{device_id}] Parse failed: {e}")
                
                # Stream remainder
                end_idx = match.end()
                remainder = buffer[end_idx:]
                if remainder:
                    await manager.send_json(device_id, {"type": "stream", "content": remainder})
        else:
            await manager.send_json(device_id, {"type": "stream", "content": chunk})

    print(f"\nSent Messages ({len(sent_messages)}):")
    for msg in sent_messages:
        print(msg)
        
    # Assertions
    # 1. Update message existing
    update_msgs = [m for m in sent_messages if m.get("type") == "update"]
    assert len(update_msgs) == 1, "Should have exactly 1 update message"
    
    # 2. No stream messages containing <data> or JSON
    for msg in sent_messages:
        if msg.get("type") == "stream":
            content = msg.get("content", "")
            assert "<data>" not in content
            assert '"suggestions"' not in content
            assert "描述文本开始" in content or content.strip() == ""
    
    print("✅ V2 Logic Verified: JSON hidden, suggestions sent, narrative streamed.")

if __name__ == "__main__":
    asyncio.run(test_structure_first_logic_v2())
