import asyncio
import sys
import os
from unittest.mock import MagicMock, AsyncMock

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.chat_handler import ChatHandler
from app.models.profile import CharacterProfile, Item

async def test_equip_logic():
    print(">>> 开始测试装备逻辑 (Backend Simulation)")
    
    # 1. Setup Mock Manager
    mock_manager = MagicMock()
    mock_manager.get_lock = MagicMock(return_value=AsyncMock())
    mock_manager.get_lock.return_value.__aenter__ = AsyncMock()
    mock_manager.get_lock.return_value.__aexit__ = AsyncMock()
    mock_manager.send_json = AsyncMock()
    
    handler = ChatHandler("test_device", mock_manager)
    
    # 2. Prepare Data
    # 玩家有一个 "翻天印" 在背包
    start_profile = CharacterProfile(
        name="TestUser",
        inventory=[Item(name="翻天印", quantity=1)],
        equipped=[]
    )
    
    cmd_data = {
        "type": "cmd",
        "content": "equip",
        "payload": "翻天印",
        "profile": start_profile.model_dump()
    }
    
    # 3. Execution
    print(f"输入: 背包=[{start_profile.inventory[0].name}], 装备=[]")
    await handler._handle_cmd(cmd_data)
    
    # 4. Verify Output
    # Check the calls to send_json. We expect "update" type with "equipped_sync"
    calls = mock_manager.send_json.call_args_list
    
    update_msg = None
    for call in calls:
        args, _ = call
        if args[1].get("type") == "update":
            update_msg = args[1]
            break
            
    if not update_msg:
        print("❌ 失败: 未收到 'update' 消息")
        return

    state = update_msg["state_update"]
    equipped = state.get("equipped_sync", [])
    inventory = state.get("inventory_sync", [])
    
    print(f"输出: equipped_sync={equipped}")
    print(f"输出: inventory_sync={inventory}")
    
    # Assertions
    if len(equipped) == 1 and equipped[0]["name"] == "翻天印":
        print("✅ 验证通过: 物品出现在已装备列表")
    else:
        print("❌ 验证失败: 已装备列表不正确")
        
    if len(inventory) == 0:
        print("✅ 验证通过: 物品从背包移除")
    else:
        print("❌ 验证失败: 物品仍在背包中")

if __name__ == "__main__":
    asyncio.run(test_equip_logic())
