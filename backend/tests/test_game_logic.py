import unittest
import sys
import os

# Ensure backend/app is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.game_logic import GameLogicEngine
from app.models.profile import CharacterProfile

class TestGameEngine(unittest.TestCase):
    def setUp(self):
        # 直接实例化 GameLogicEngine（纯逻辑，无网络依赖）
        self.engine = GameLogicEngine("test_dev")


    def test_item_stacking(self):
        """[P1-#4] 后端不再修改 inventory，只做数据增强，新物品由前端处理"""
        profile = CharacterProfile(name="Test")
        from app.models.profile import Item
        profile.inventory = [Item(name="桃子", quantity=1)]
        
        # Action: AI 输出获得 2个 桃子
        changes = {"new_items": [{"name": "桃子", "quantity": 2}]}
        self.engine.apply(profile, changes)
        
        # Assert: 后端不修改 inventory（前端负责合并）
        self.assertEqual(len(profile.inventory), 1)
        self.assertEqual(profile.inventory[0].quantity, 1)  # 不变
        # new_items 仍保留在 changes 中供前端消费
        self.assertIn("new_items", changes)

    def test_new_item_acquisition(self):
        """[P1-#4] 后端不追加 inventory，new_items 保留供前端处理"""
        profile = CharacterProfile(name="Test")
        profile.inventory = []
        
        changes = {"new_items": [{"name": "剑", "quantity": 1}]}
        self.engine.apply(profile, changes)
        
        # 后端不修改 inventory
        self.assertEqual(len(profile.inventory), 0)
        # new_items 仍在 changes 中
        self.assertIn("new_items", changes)

    def test_stat_update(self):
        """测试属性更新逻辑 (Normal Update)"""
        profile = CharacterProfile(name="Test", stats={"physique": 10, "wisdom": 10, "luck": 10, "charisma": 10})
        
        # Test normal update
        changes = {"stat_changes": {"physique": 5}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.stats["physique"], 15)
        
        # NOTE: Clamping (A4) is not yet implemented, so we don't test for 9999 -> 50 capping here.
        # If A4 is implemented later, add a test case for extreme values.

    def test_realm_breakthrough(self):
        """测试境界突破"""
        profile = CharacterProfile(name="Test", realm="凡人")
        
        # 模拟 AI 输出包含突破关键词
        # 测试「练气期」→「炼气期」的自动规范化
        changes = {"realm_change": "练气期"}
        self.engine.apply(profile, changes)
        # 规范化后应为「炼气期」
        self.assertEqual(profile.realm, "炼气期")

    def test_time_passing(self):
        """测试时间流逝"""
        profile = CharacterProfile(name="Test", age=16, current_time=0)
        
        changes = {"time_passed": 12.0} # 1 year
        self.engine.apply(profile, changes)
        
        self.assertEqual(profile.current_time, 12.0)
        self.assertEqual(profile.age, 17) # 16 + 1

    # === P2-4: 边界场景测试 ===

    def test_equip_slot_full_rejection(self):
        """[A2] 装备栏满时拒绝装备新物品"""
        from app.models.profile import Item
        profile = CharacterProfile(name="Test")
        # 预填 3 个装备 (MAX_EQUIP_SLOTS = 3)
        profile.equipped = [
            Item(name="剑A"),
            Item(name="剑B"),
            Item(name="剑C"),
        ]
        profile.inventory = [Item(name="剑D")]

        changes = {"equip_item": "剑D"}
        self.engine.apply(profile, changes)

        # Assert: 装备栏仍为 3，剑D 仍在背包
        self.assertEqual(len(profile.equipped), 3)
        self.assertEqual(len(profile.inventory), 1)
        self.assertEqual(profile.inventory[0].name, "剑D")

    def test_game_over_on_lifespan(self):
        """寿元耗尽时触发 game_over"""
        profile = CharacterProfile(name="Test", age=99.5, lifespan=100, current_time=0)
        
        changes = {"time_passed": 12.0}  # +1 年 → age 100.5 >= lifespan 100
        self.engine.apply(profile, changes)
        
        self.assertTrue(changes.get("game_over"))
        self.assertAlmostEqual(profile.age, 100.5, places=1)

    def test_empty_stat_changes_safe(self):
        """空 stat_changes dict 不应崩溃"""
        profile = CharacterProfile(name="Test", stats={"physique": 10, "wisdom": 10, "luck": 10, "charisma": 10})
        
        changes = {"stat_changes": {}}
        self.engine.apply(profile, changes)
        
        # 属性不变
        self.assertEqual(profile.stats["physique"], 10)
        # 不应有 stat_up 键
        self.assertNotIn("stat_up", changes)

    def test_invalid_stat_key_ignored(self):
        """不存在的属性 key 被忽略"""
        profile = CharacterProfile(name="Test", stats={"physique": 10, "wisdom": 10, "luck": 10, "charisma": 10})
        
        changes = {"stat_changes": {"nonexistent_stat": 999}}
        self.engine.apply(profile, changes)
        
        # 原属性不变
        self.assertEqual(profile.stats["physique"], 10)

    def test_parse_cn_num_boundaries(self):
        """parse_cn_num 边界值测试"""
        from app.services.game_service import parse_cn_num
        
        self.assertEqual(parse_cn_num("十"), 10)
        self.assertEqual(parse_cn_num("二十五"), 25)
        self.assertEqual(parse_cn_num("三百"), 300)
        self.assertEqual(parse_cn_num("三千"), 3000)
        self.assertEqual(parse_cn_num("两"), 2)
        self.assertEqual(parse_cn_num("42"), 42)
        self.assertEqual(parse_cn_num(""), 1)
        self.assertEqual(parse_cn_num("xyz"), 1)

    # === 新增：_apply_game_logic 未覆盖分支 ===

    def test_npc_update_new(self):
        """NPC 更新：新 NPC 自动创建"""
        profile = CharacterProfile(name="Test")
        changes = {"npc_updates": {"云中子": {"status": "已相遇", "relation_change": 10}}}
        self.engine.apply(profile, changes)
        self.assertIn("云中子", profile.npc_states)
        self.assertEqual(profile.npc_states["云中子"]["relation"], 10)

    def test_npc_update_existing(self):
        """NPC 更新：已有 NPC 增量修改"""
        profile = CharacterProfile(name="Test")
        # 赵公明是预设 NPC，relation 默认为 0
        changes = {"npc_updates": {"赵公明": {"status": "结盟", "relation_change": 20}}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.npc_states["赵公明"]["status"], "结盟")
        self.assertEqual(profile.npc_states["赵公明"]["relation"], 20)

    def test_world_flags_add(self):
        """world_flags 追加并去重"""
        profile = CharacterProfile(name="Test")
        profile.world_flags = {"flag_a"}
        changes = {"world_flags_add": ["flag_b", "flag_a"]}
        self.engine.apply(profile, changes)
        self.assertEqual(len(profile.world_flags), 2)
        self.assertIn("flag_b", profile.world_flags)

    def test_world_log_truncation(self):
        """world_log 超过 50 条时截断"""
        profile = CharacterProfile(name="Test")
        profile.world_log = [{"event": f"E{i}"} for i in range(48)]
        changes = {"world_log_add": [{"event": "new1"}, {"event": "new2"}, {"event": "new3"}]}
        self.engine.apply(profile, changes)
        self.assertEqual(len(profile.world_log), 50)  # 截断到 50
        self.assertEqual(profile.world_log[-1]["event"], "new3")

    def test_realm_lifespan_bonus(self):
        """境界突破时应用寿元加成"""
        from app.core.config import REALM_MAP
        profile = CharacterProfile(name="Test", realm="凡人", lifespan=100)
        changes = {"realm_change": "炼气期"}
        self.engine.apply(profile, changes)
        expected_bonus = REALM_MAP.get("炼气期", {}).get("lifespan_bonus", 0)
        self.assertEqual(profile.lifespan, 100 + expected_bonus)
        self.assertEqual(profile.realm, "炼气期")
        self.assertIn("realm_up", changes)

    def test_equip_normal_flow(self):
        """正常装备流程：物品从背包移到装备栏"""
        from app.models.profile import Item
        profile = CharacterProfile(name="Test")
        profile.inventory = [Item(name="仙剑", quantity=1)]
        profile.equipped = []
        changes = {"equip_item": "仙剑"}
        self.engine.apply(profile, changes)
        self.assertEqual(len(profile.equipped), 1)
        self.assertEqual(profile.equipped[0].name, "仙剑")
        self.assertEqual(len(profile.inventory), 0)

    def test_unequip_returns_to_inventory(self):
        """卸装后物品回到背包"""
        from app.models.profile import Item
        profile = CharacterProfile(name="Test")
        profile.equipped = [Item(name="仙剑", quantity=1)]
        profile.inventory = []
        changes = {"unequip_item": "仙剑"}
        self.engine.apply(profile, changes)
        self.assertEqual(len(profile.equipped), 0)
        self.assertEqual(len(profile.inventory), 1)
        self.assertEqual(profile.inventory[0].name, "仙剑")

    def test_mood_update(self):
        """mood 更新应同步到 profile 和 final_state"""
        profile = CharacterProfile(name="Test")
        changes = {"mood": "愤怒"}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.current_mood, "愤怒")
        self.assertEqual(changes["current_mood"], "愤怒")


if __name__ == '__main__':
    unittest.main()
