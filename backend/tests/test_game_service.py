"""
game_service.py 核心函数测试
覆盖: get_narrative_pace, format_npc_states, format_memory,
       format_world_log_snippet, apply_talent_passives, get_active_timeline_events
"""
import unittest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.game_service import (
    get_narrative_pace, get_current_time_display, get_current_quest,
    get_origin_display, format_npc_states, format_memory,
    format_world_log_snippet, apply_talent_passives, parse_cn_num,
    get_active_timeline_events
)
from app.models.profile import CharacterProfile, Item


class TestNarrativePace(unittest.TestCase):
    """测试叙事节奏函数（含境界参数）"""

    def test_low_realm_slow_pace(self):
        """低境界 + 早期时间 → 慢节奏"""
        result = get_narrative_pace(12.0, "凡人")  # 第2年
        self.assertIn("慢节奏", result)

    def test_low_realm_mid_time(self):
        """低境界 + 中期时间 → 中节奏"""
        result = get_narrative_pace(120.0, "筑基期")  # 第11年
        self.assertIn("中节奏", result)

    def test_high_realm_overrides_time(self):
        """元婴期即使在第1年也应快节奏"""
        result = get_narrative_pace(1.0, "元婴期")
        self.assertIn("快节奏", result)

    def test_tribulation_realm_decisive(self):
        """渡劫期 → 决战节奏"""
        result = get_narrative_pace(1.0, "渡劫期")
        self.assertIn("决战节奏", result)

    def test_great_ascension_decisive(self):
        """大乘期 → 决战节奏"""
        result = get_narrative_pace(1.0, "大乘期")
        self.assertIn("决战节奏", result)

    def test_default_realm_param(self):
        """默认 realm='凡人' 时走时间逻辑"""
        result = get_narrative_pace(360.0)  # 第31年，无 realm 参数
        self.assertIn("决战节奏", result)

    def test_invalid_realm_falls_back(self):
        """未知境界名回退到时间逻辑"""
        result = get_narrative_pace(1.0, "不存在的境界")
        self.assertIn("慢节奏", result)


class TestTimeAndQuest(unittest.TestCase):
    """测试时间显示和任务阶段"""

    def test_time_display_year_1(self):
        self.assertEqual(get_current_time_display(0), "帝辛1年")

    def test_time_display_year_10(self):
        self.assertEqual(get_current_time_display(108), "帝辛10年")

    def test_quest_early(self):
        quest = get_current_quest(12)  # 第2年
        self.assertIn("phase", quest)

    def test_quest_late(self):
        quest = get_current_quest(500)  # 第42年
        self.assertIn("phase", quest)

    def test_origin_display(self):
        self.assertEqual(get_origin_display("chan_jiao"), "阐教弟子")
        self.assertEqual(get_origin_display("unknown"), "unknown")


class TestFormatNpcStates(unittest.TestCase):
    """测试 NPC 状态格式化"""

    def test_empty_npc_states(self):
        result = format_npc_states({})
        self.assertIn("尚未结识", result)

    def test_basic_npc_formatting(self):
        states = {
            "赵公明": {"status": "已相遇", "relation": 30, "faction": "截教"},
        }
        result = format_npc_states(states)
        self.assertIn("赵公明", result)
        self.assertIn("截教", result)
        self.assertIn("友", result)  # relation > 20 → 友

    def test_enemy_relation(self):
        states = {"申公豹": {"status": "敌对", "relation": -50}}
        result = format_npc_states(states)
        self.assertIn("敌", result)

    def test_max_8_npcs(self):
        """超过 8 个 NPC 时应截断并显示省略信息"""
        states = {f"NPC_{i}": {"status": "已相遇", "relation": i} for i in range(12)}
        result = format_npc_states(states)
        self.assertIn("另有", result)

    def test_neutral_relation(self):
        states = {"路人": {"status": "初见", "relation": 0}}
        result = format_npc_states(states)
        self.assertIn("中", result)


class TestFormatMemory(unittest.TestCase):
    """测试记忆格式化"""

    def test_empty_memory(self):
        result = format_memory({})
        self.assertEqual(result, "")

    def test_full_memory(self):
        mem = {
            "summary": "主角拜师截教",
            "events": ["拜师", "获得定海珠", "大战"],
            "key_npcs": [{"name": "赵公明", "relation": "师父"}],
            "world_impact": ["殷商好感+30"]
        }
        result = format_memory(mem)
        self.assertIn("前情提要", result)
        self.assertIn("拜师", result)
        self.assertIn("赵公明", result)
        self.assertIn("世界影响", result)

    def test_events_truncated_to_5(self):
        """事件列表应只保留最近 5 条"""
        mem = {"events": [f"事件{i}" for i in range(10)]}
        result = format_memory(mem)
        self.assertIn("事件9", result)
        self.assertNotIn("事件0", result)


class TestWorldLogSnippet(unittest.TestCase):
    def test_empty_log(self):
        result = format_world_log_snippet([])
        self.assertIn("尚无", result)

    def test_recent_3_entries(self):
        logs = [{"time": f"帝辛{i}年", "event": f"事件{i}"} for i in range(5)]
        result = format_world_log_snippet(logs)
        self.assertIn("事件4", result)
        self.assertIn("事件3", result)
        self.assertNotIn("事件0", result)


class TestTalentPassives(unittest.TestCase):
    """测试天赋被动效果"""

    def test_heaven_jealousy_triggers(self):
        """天妒英才：第 24 回合触发扣寿"""
        profile = CharacterProfile(
            name="Test", talents=["天妒英才"],
            interaction_count=24, lifespan=100, current_time=288
        )
        state = {}
        apply_talent_passives(profile, state, "test_dev")
        self.assertEqual(profile.lifespan, 97)  # 100 - 3
        self.assertEqual(state["lifespan"], 97)

    def test_heaven_jealousy_no_trigger(self):
        """天妒英才：非 24 的倍数不触发"""
        profile = CharacterProfile(
            name="Test", talents=["天妒英才"],
            interaction_count=25, lifespan=100
        )
        state = {}
        apply_talent_passives(profile, state, "test_dev")
        self.assertEqual(profile.lifespan, 100)

    def test_fairy_affinity_gift(self):
        """仙缘深厚：首次交互赠送宝物"""
        profile = CharacterProfile(
            name="Test", talents=["仙缘深厚"],
            interaction_count=1
        )
        state = {}
        apply_talent_passives(profile, state, "test_dev")
        self.assertEqual(len(profile.inventory), 1)
        self.assertEqual(profile.inventory[0].name, "聚宝盆")
        self.assertIn("new_items", state)

    def test_fairy_affinity_no_repeat(self):
        """仙缘深厚：非首次不重复赠送"""
        profile = CharacterProfile(
            name="Test", talents=["仙缘深厚"],
            interaction_count=2
        )
        state = {}
        apply_talent_passives(profile, state, "test_dev")
        self.assertEqual(len(profile.inventory), 0)

    def test_no_talent_no_effect(self):
        """无天赋不触发任何效果"""
        profile = CharacterProfile(name="Test", talents=[], interaction_count=24, lifespan=100)
        state = {}
        apply_talent_passives(profile, state, "test_dev")
        self.assertEqual(profile.lifespan, 100)


class TestParseCnNumExtended(unittest.TestCase):
    """扩展中文数字解析测试"""

    def test_compound_numbers(self):
        self.assertEqual(parse_cn_num("一千二百"), 1200)
        self.assertEqual(parse_cn_num("三百五十"), 350)

    def test_special_two(self):
        self.assertEqual(parse_cn_num("两百"), 200)

    def test_single_digits(self):
        self.assertEqual(parse_cn_num("九"), 9)
        self.assertEqual(parse_cn_num("一"), 1)


if __name__ == '__main__':
    unittest.main()
