from main import Item, ICONIC_ARTIFACTS, CharacterProfile

def test_iconic_artifacts_definitions():
    assert "番天印" in ICONIC_ARTIFACTS
    assert ICONIC_ARTIFACTS["番天印"]["rarity"] == "SSR"
    print("✅ Iconic definitions verified.")

def test_item_creation_logic():
    # Simulate AI output
    ai_output_item = {"name": "番天印", "type": "法宝", "desc": "Placeholder"}
    
    # Logic from websocket_endpoint (simulated)
    base_data = ai_output_item
    if ai_output_item["name"] in ICONIC_ARTIFACTS:
        base_data = {**ai_output_item, **ICONIC_ARTIFACTS[ai_output_item["name"]]}
    
    new_item = Item(
        name=base_data["name"],
        type=base_data.get("type", "其他"),
        desc=base_data.get("desc", ""),
        quantity=base_data.get("quantity", 1),
        rarity=base_data.get("rarity", "N"),
        effect=base_data.get("effect", {})
    )
    
    assert new_item.rarity == "SSR"
    assert new_item.effect["combat"] == 200
    print("✅ Iconic item creation verified.")

def test_equipment_logic():
    # 1. Init Profile
    profile = CharacterProfile(name="TestPlayer")
    profile.stats = {"physique": 10, "combat": 0} # Base stats
    
    # 2. Create Equipment
    sword = Item(name="TestSword", type="法宝", rarity="R", effect={"physique": 5, "combat": 10})
    profile.inventory.append(sword)
    
    # 3. Equip logic (Simulate cmd)
    target = next((i for i in profile.inventory if i.name == "TestSword"), None)
    if target:
        profile.inventory.remove(target)
        profile.equipped.append(target)
    
    # 4. Verify Equipped
    assert len(profile.equipped) == 1
    assert len(profile.inventory) == 0
    assert profile.equipped[0].name == "TestSword"
    
    # 5. Verify Effective Stats
    eff_stats = profile.get_effective_stats()
    assert eff_stats["physique"] == 15 # (10 + 5)
    assert eff_stats.get("combat", 0) == 10 # (0 + 10)
    
    print("✅ Equip logic & Stat calculation verified.")
    
    # 6. Unequip logic
    target = next((i for i in profile.equipped if i.name == "TestSword"), None)
    if target:
        profile.equipped.remove(target)
        profile.inventory.append(target)
        
    # 7. Verify Unequipped
    assert len(profile.equipped) == 0
    assert len(profile.inventory) == 1
    
    eff_stats = profile.get_effective_stats()
    assert eff_stats["physique"] == 10
    
    print("✅ Unequip logic verified.")

if __name__ == "__main__":
    try:
        test_iconic_artifacts_definitions()
        test_item_creation_logic()
        test_equipment_logic()
        print("ALL TESTS PASSED")
    except Exception as e:
        print(f"FAILED: {e}")
        exit(1)
