"""
边缘情况专项测试 — 覆盖 E1-E9 加固点
"""
import unittest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.game_logic import GameLogicEngine
from app.models.profile import CharacterProfile, Item
from app.services.game_service import parse_cn_num


class TestEdgeCaseHardening(unittest.TestCase):
    def setUp(self):
        self.engine = GameLogicEngine("edge_test")

    # === E1: NPC relation clamp ===

    def test_npc_relation_string_ignored(self):
        """AI 输出 relation_change='友好'(字符串) 不崩溃"""
        profile = CharacterProfile(name="T")
        changes = {"npc_updates": {"赵公明": {"relation_change": "友好"}}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.npc_states["赵公明"]["relation"], 0)  # 无效值不变

    def test_npc_relation_clamped_positive(self):
        """单次 relation 变动不超过 +20"""
        profile = CharacterProfile(name="T")
        changes = {"npc_updates": {"赵公明": {"relation_change": 999}}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.npc_states["赵公明"]["relation"], 20)  # clamp 到 20

    def test_npc_relation_clamped_negative(self):
        """单次 relation 变动不低于 -20"""
        profile = CharacterProfile(name="T")
        changes = {"npc_updates": {"赵公明": {"relation_change": -999}}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.npc_states["赵公明"]["relation"], -20)

    def test_npc_relation_total_bounded(self):
        """总 relation 不超过 [-100, 100]"""
        profile = CharacterProfile(name="T")
        profile.npc_states["赵公明"]["relation"] = 95
        changes = {"npc_updates": {"赵公明": {"relation_change": 20}}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.npc_states["赵公明"]["relation"], 100)

    # === E2: stat_changes type safety + clamp ===

    def test_stat_string_value_skipped(self):
        """AI 输出 stat_changes={'physique': 'abc'} 不崩溃"""
        profile = CharacterProfile(name="T", stats={"physique": 10, "wisdom": 10, "luck": 10, "charisma": 10})
        changes = {"stat_changes": {"physique": "abc"}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.stats["physique"], 10)  # 不变

    def test_stat_clamped_to_10(self):
        """单次 stat 变动 clamp 到 ±10"""
        profile = CharacterProfile(name="T", stats={"physique": 10, "wisdom": 10, "luck": 10, "charisma": 10})
        changes = {"stat_changes": {"physique": 50}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.stats["physique"], 20)  # 10 + clamp(50→10)

    def test_stat_floor_zero(self):
        """stat 不会变为负数"""
        profile = CharacterProfile(name="T", stats={"physique": 3, "wisdom": 10, "luck": 10, "charisma": 10})
        changes = {"stat_changes": {"physique": -10}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.stats["physique"], 0)  # max(0, 3-10)

    # === E3: world_flags type filter ===

    def test_world_flags_non_string_ignored(self):
        """非字符串 flag 被过滤"""
        profile = CharacterProfile(name="T")
        changes = {"world_flags_add": ["good_flag", 123, {"bad": True}, None]}
        self.engine.apply(profile, changes)
        self.assertIn("good_flag", profile.world_flags)
        self.assertEqual(len(profile.world_flags), 1)

    def test_world_flags_long_string_ignored(self):
        """超长字符串 flag 被过滤"""
        profile = CharacterProfile(name="T")
        changes = {"world_flags_add": ["ok", "x" * 100]}
        self.engine.apply(profile, changes)
        self.assertIn("ok", profile.world_flags)
        self.assertEqual(len(profile.world_flags), 1)

    # === E4: parse_cn_num 万 ===

    def test_parse_wan(self):
        self.assertEqual(parse_cn_num("一万"), 10000)

    def test_parse_wan_compound(self):
        self.assertEqual(parse_cn_num("一万三千"), 13000)

    def test_parse_two_wan(self):
        self.assertEqual(parse_cn_num("两万"), 20000)

    # === E5: 境界降级保护 ===

    def test_realm_downgrade_rejected(self):
        """金丹期 → 炼气期 应被拒绝"""
        profile = CharacterProfile(name="T", realm="金丹期")
        changes = {"realm_change": "炼气期"}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.realm, "金丹期")  # 不变
        self.assertNotIn("realm_up", changes)

    def test_realm_same_rejected(self):
        """同境界不重复触发"""
        profile = CharacterProfile(name="T", realm="筑基期")
        changes = {"realm_change": "筑基期"}
        self.engine.apply(profile, changes)
        self.assertNotIn("realm_up", changes)

    def test_realm_upgrade_still_works(self):
        """正常升级仍然生效"""
        profile = CharacterProfile(name="T", realm="凡人", lifespan=100)
        changes = {"realm_change": "炼气期"}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.realm, "炼气期")
        self.assertIn("realm_up", changes)

    # === E6: time_passed 上限 ===

    def test_time_passed_capped(self):
        """time_passed=99999 被 clamp 到 120"""
        profile = CharacterProfile(name="T", age=16, current_time=0)
        changes = {"time_passed": 99999}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.current_time, 120)  # clamp
        self.assertEqual(profile.age, 26.0)  # 16 + 120/12

    def test_time_passed_negative_capped(self):
        """负 time_passed 被 clamp 到 0"""
        profile = CharacterProfile(name="T", age=16, current_time=10)
        changes = {"time_passed": -50}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.current_time, 10)  # 不变

    # === E8: NPC update 非 dict 数据 ===

    def test_npc_update_non_dict_skipped(self):
        """NPC 更新值为字符串时不崩溃"""
        profile = CharacterProfile(name="T")
        changes = {"npc_updates": {"赵公明": "这不是dict"}}
        self.engine.apply(profile, changes)
        # 不应崩溃，赵公明状态不变
        self.assertEqual(profile.npc_states["赵公明"]["status"], "未相遇")

    # === E9: memory 非 dict 类型 ===

    def test_memory_string_ignored(self):
        """memory 为字符串时不崩溃"""
        profile = CharacterProfile(name="T")
        changes = {"memory": "这不是dict"}
        self.engine.apply(profile, changes)
        # 不应崩溃，memory 保持原样

    def test_memory_dict_updates(self):
        """memory 为 dict 时正常更新"""
        profile = CharacterProfile(name="T")
        changes = {"memory": {"summary": "拜师截教"}}
        self.engine.apply(profile, changes)
        self.assertEqual(profile.memory["summary"], "拜师截教")


if __name__ == '__main__':
    unittest.main()
