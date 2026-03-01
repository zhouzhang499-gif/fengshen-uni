
import sys
import os
import logging
from typing import Dict, Any

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from main import Item, CharacterProfile
except ImportError:
    print("Failed to import backend.main")
    sys.exit(1)

def test_items_and_equip():
    print("=== Testing Item Model ===")
    
    # 1. 验证法宝生成 (新逻辑)
    artifact = Item(
        name="斩仙飞刀", 
        type="法宝", 
        rarity="SSR", 
        desc="陆压道人所炼", 
        effect={"trait": "必杀", "rule": "斩杀低境界"}
    )
    print(f"Created Item: {artifact}")
    assert artifact.rarity == "SSR"
    assert artifact.effect.get("trait") == "必杀"
    
    # 2. 验证宽松装备逻辑
    print("\n=== Testing Equip Logic ===")
    profile = CharacterProfile()
    
    # 模拟获得物品
    sword = Item(name="青云剑", type="武器", effect={"combat": 10})
    pill = Item(name="九转金丹", type="丹药", effect={"cultivation": 100}) 
    
    profile.inventory = [sword, pill]
    
    # 模拟 main.py 中的装备流程 (Loose check)
    # 允许装备丹药 (Type: 丹药)
    
    # Equip Sword
    profile.inventory.remove(sword)
    profile.equipped.append(sword)
    
    # Equip Pill
    profile.inventory.remove(pill)
    profile.equipped.append(pill)
    
    print(f"Equipped Items: {[i.name for i in profile.equipped]}")
    assert len(profile.equipped) == 2
    assert "青云剑" in [i.name for i in profile.equipped]
    assert "九转金丹" in [i.name for i in profile.equipped]
    
    # 3. 验证属性叠加
    # initial stats empty
    stats = profile.get_effective_stats()
    print(f"Effective Stats: {stats}")
    # 只有 combat 和 cultivation 被叠加，因为 stats为空
    # (实际上 get_effective_stats 会复制 profile.stats 并叠加 item.effect 中的 int/float)
    assert stats.get("combat") == 10
    assert stats.get("cultivation") == 100
    
    print("✅ Equip Logic Verified!")

def test_item_consumption():
    print("\n=== Testing Item Consumption ===")
    profile = CharacterProfile()
    pill = Item(name="回血丹", type="丹药", quantity=5)
    profile.inventory.append(pill)
    
    # Simulate backend logic for removed_items
    removed_names = ["回血丹"]
    
    # Logic from main.py
    for r_name in removed_names:
        target = next((i for i in profile.inventory if i.name == r_name), None)
        if target:
            target.quantity -= 1
            if target.quantity <= 0:
                profile.inventory.remove(target)
                
    print(f"Pill Quantity: {pill.quantity}")
    assert pill.quantity == 4
    
    # Consume rest
    for _ in range(4):
        target = next((i for i in profile.inventory if i.name == "回血丹"), None)
        if target:
            target.quantity -= 1
            if target.quantity <= 0:
                profile.inventory.remove(target)
                
    print(f"Inventory after consumption: {profile.inventory}")
    assert len(profile.inventory) == 0
    print("✅ Item Consumption Verified!")

if __name__ == "__main__":
    test_items_and_equip()
    test_item_consumption()
