import sys
import os
import asyncio
import json
import re
from unittest.mock import AsyncMock, MagicMock

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

async def mock_call_deepseek_stream(sys_prompt, history, user_input):
    yield "<data>\n"
    yield '{\n  "suggestions": ["攻击", "逃跑"],\n  "hp_change": -10\n}\n'
    yield "</data>\n"
    yield "你遭遇了一只猛虎..."
    yield "它向你扑来！"

async def test_structure_first_logic():
    print("=== Testing Structure First Logic ===")
    
    # Mocks
    manager = MagicMock()
    manager.send_json = AsyncMock()
    device_id = "test_device"
    
    # Inputs
    sys_prompt = "test prompt"
    history = []
    user_input = "test input"
    
    # Logic copied from main.py (simulated)
    print("Simulating stream processing...")
    
    full_resp = ""
    buffer = ""
    data_block_parsed = False
    
    sent_messages = []
    
    # Wrapper to capture sent messages
    async def capture_send_json(client_id, data):
        sent_messages.append(data)
    
    manager.send_json.side_effect = capture_send_json

    async for chunk in mock_call_deepseek_stream(sys_prompt, history, user_input):
        full_resp += chunk
        buffer += chunk
        
        # 尝试优先提取 <data> 块
        if not data_block_parsed:
            # 检查是否包含完整的 data 块
            data_match = re.search(r'<data>(.*?)</data>', buffer, re.DOTALL)
            if data_match:
                json_str = data_match.group(1).strip()
                try:
                    # 尝试修复并解析 JSON
                    repaired = json_str + '}' * (json_str.count('{') - json_str.count('}')) + ']' * (json_str.count('[') - json_str.count(']'))
                    final_state = json.loads(repaired)
                    data_block_parsed = True
                    print(f"[{device_id}] ⚡ Structure First: Data block parsed early!")
                    
                    # 立即发送 suggestions 给前端 (类型为 update)
                    if "suggestions" in final_state:
                        await manager.send_json(device_id, {
                            "type": "update",
                            "suggestions": final_state["suggestions"]
                        })
                        
                except Exception as e:
                    print(f"[{device_id}] Early data parse failed: {e}")
        
        # 实时发送文本增量 (Stream)
        display_chunk = chunk
        # 简单脱敏: 如果 chunk 包含 <data 标签，则隐藏
        if "<data" in display_chunk or "</data" in display_chunk:
                display_chunk = display_chunk.replace("<data>", "").replace("</data>", "")
                
        await manager.send_json(device_id, {
            "type": "stream",
            "content": display_chunk
        })

    print(f"\nSent Messages ({len(sent_messages)}):")
    for msg in sent_messages:
        print(msg)
        
    # Assertions
    # 1. Check if 'update' message with suggestions was sent
    update_msgs = [m for m in sent_messages if m.get("type") == "update" and "suggestions" in m]
    assert len(update_msgs) > 0, "No update message with suggestions found"
    print("✅ Assertion Passed: Suggestions sent immediately.")
    
    # 2. Check if the update message came BEFORE the narrative content
    narrative_start_index = next((i for i, m in enumerate(sent_messages) if m.get("type") == "stream" and "猛虎" in m.get("content", "")), -1)
    
    # Note: The stream logic sends 'stream' for every chunk.
    # The 'update' is inserted when </data> arrives.
    # In mock:
    # Chunk 1: <data>\n -> stream
    # Chunk 2: JSON -> stream
    # Chunk 3: </data>\n -> <data> found! -> update sent -> stream (stripped)
    # Chunk 4: Narrative -> stream
    
    # So update should come before message with "猛虎"
    update_msg = update_msgs[0]
    update_index = -1
    for i, m in enumerate(sent_messages):
        if m is update_msg:
             update_index = i
             break
             
    assert update_index != -1
    assert update_index < narrative_start_index, f"Update (idx {update_index}) should be before narrative (idx {narrative_start_index})"
    print("✅ Assertion Passed: Suggestions sent before narrative.")

    assert update_msgs[0]["suggestions"] == ["攻击", "逃跑"], "Suggestions content mismatch"
    print("✅ Assertion Passed: Suggestions content correct.")

    # 3. Check if <data> tags were stripped from stream
    for msg in sent_messages:
        if msg.get("type") == "stream":
            content = msg.get("content", "")
            # We only strip exact tags, newlines might remain.
            assert "<data>" not in content, f"Found <data> tag in stream: {content}"
            assert "</data>" not in content, f"Found </data> tag in stream: {content}"
    print("✅ Assertion Passed: <data> tags stripped from stream.")

if __name__ == "__main__":
    asyncio.run(test_structure_first_logic())
