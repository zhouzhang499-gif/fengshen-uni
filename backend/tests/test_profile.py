"""
profile.py 模型测试
覆盖: CharacterProfile, Item, get_effective_stats
"""
import unittest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.models.profile import CharacterProfile, Item


class TestItem(unittest.TestCase):
    """Item 模型基础测试"""

    def test_default_values(self):
        item = Item(name="测试物品")
        self.assertEqual(item.type, "其他")
        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.rarity, "N")
        self.assertEqual(item.effect, {})

    def test_custom_effect(self):
        item = Item(name="天印", effect={"combat": 15, "trait": "眩晕"})
        self.assertEqual(item.effect["combat"], 15)
        self.assertEqual(item.effect["trait"], "眩晕")


class TestCharacterProfile(unittest.TestCase):
    """CharacterProfile 模型测试"""

    def test_defaults(self):
        p = CharacterProfile()
        self.assertEqual(p.name, "无名氏")
        self.assertEqual(p.realm, "凡人")
        self.assertEqual(p.age, 16.0)
        self.assertEqual(p.lifespan, 100)

    def test_effective_stats_no_equipment(self):
        """无装备时 effective_stats == base stats"""
        p = CharacterProfile(stats={"physique": 10, "wisdom": 5})
        eff = p.get_effective_stats()
        self.assertEqual(eff["physique"], 10)
        self.assertEqual(eff["wisdom"], 5)

    def test_effective_stats_with_equipment(self):
        """装备增加属性"""
        p = CharacterProfile(
            stats={"physique": 10, "wisdom": 5, "luck": 3},
            equipped=[
                Item(name="铁剑", effect={"physique": 5}),
                Item(name="灵石", effect={"wisdom": 3, "luck": 2}),
            ]
        )
        eff = p.get_effective_stats()
        self.assertEqual(eff["physique"], 15)  # 10 + 5
        self.assertEqual(eff["wisdom"], 8)     # 5 + 3
        self.assertEqual(eff["luck"], 5)       # 3 + 2

    def test_effective_stats_ignores_trait(self):
        """trait 是字符串，不应被当数值累加"""
        p = CharacterProfile(
            stats={"physique": 10},
            equipped=[Item(name="天印", effect={"trait": "眩晕", "physique": 3})]
        )
        eff = p.get_effective_stats()
        self.assertEqual(eff["physique"], 13)
        self.assertNotIn("trait", eff)  # trait 不是数值，不应出现

    def test_effective_stats_preserves_base(self):
        """get_effective_stats 不应修改原始 stats"""
        p = CharacterProfile(
            stats={"physique": 10},
            equipped=[Item(name="剑", effect={"physique": 5})]
        )
        _ = p.get_effective_stats()
        self.assertEqual(p.stats["physique"], 10)  # 原始值不变

    def test_npc_states_default(self):
        """默认 NPC 状态包含预设角色"""
        p = CharacterProfile()
        self.assertIn("赵公明", p.npc_states)
        self.assertIn("姜子牙", p.npc_states)
        self.assertEqual(p.npc_states["赵公明"]["status"], "未相遇")

    def test_world_flags_is_set(self):
        """world_flags 是 Set 类型，自动去重"""
        p = CharacterProfile()
        p.world_flags.add("saved_ao_bing")
        p.world_flags.add("saved_ao_bing")
        self.assertEqual(len(p.world_flags), 1)

    def test_serialization_roundtrip(self):
        """model_dump → 重建应保持数据一致"""
        p = CharacterProfile(
            name="测试侠", realm="金丹期", age=30,
            stats={"physique": 20, "wisdom": 15, "luck": 10, "charisma": 8},
            inventory=[Item(name="丹药", quantity=3)],
            equipped=[Item(name="仙剑", effect={"physique": 5})]
        )
        data = p.model_dump()
        p2 = CharacterProfile(**data)
        self.assertEqual(p2.name, "测试侠")
        self.assertEqual(p2.realm, "金丹期")
        self.assertEqual(len(p2.inventory), 1)
        self.assertEqual(p2.inventory[0].quantity, 3)


if __name__ == '__main__':
    unittest.main()
