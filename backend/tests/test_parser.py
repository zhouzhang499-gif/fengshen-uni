import unittest
import sys
import os

# Ensure backend/app is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.utils.parser import ResponseParser

class TestResponseParser(unittest.TestCase):
    def test_extract_xml_data(self):
        text = """
        Here is the story...
        <data>
        {
            "stat_changes": {"physique": 1},
            "suggestions": ["Run"]
        }
        </data>
        """
        data = ResponseParser.extract_json(text)
        self.assertIsNotNone(data)
        self.assertEqual(data["stat_changes"]["physique"], 1)
        self.assertEqual(data["suggestions"], ["Run"])

    def test_extract_markdown_json(self):
        text = """
        Analysis complete.
        ```json
        {
            "stat_changes": {"wisdom": 1}
        }
        ```
        """
        data = ResponseParser.extract_json(text)
        self.assertIsNotNone(data)
        self.assertEqual(data["stat_changes"]["wisdom"], 1)

    def test_extract_raw_json(self):
        text = """
        Some ignored text.
        {
            "event": "Test"
        }
        End text.
        """
        data = ResponseParser.extract_json(text)
        self.assertIsNotNone(data)
        self.assertEqual(data["event"], "Test")

    def test_extract_trailing_comma_repair(self):
        text = """
        <data>
        {
            "list": [1, 2, 3,],
            "obj": {"a": 1,}
        }
        </data>
        """
        data = ResponseParser.extract_json(text)
        self.assertIsNotNone(data)
        self.assertEqual(data["list"], [1, 2, 3])
        self.assertEqual(data["obj"]["a"], 1)

    def test_extract_failure(self):
        text = "No json here."
        data = ResponseParser.extract_json(text)
        self.assertIsNone(data)


class TestSanitize(unittest.TestCase):
    """[P2-#16] sanitize 白名单过滤测试"""

    def test_known_keys_pass(self):
        data = {"suggestions": ["a"], "stat_changes": {"physique": 1}, "time_passed": 6}
        result = ResponseParser.sanitize(data)
        self.assertEqual(len(result), 3)
        self.assertIn("suggestions", result)

    def test_unknown_keys_filtered(self):
        data = {"suggestions": ["a"], "evil_inject": True, "hack": 999}
        result = ResponseParser.sanitize(data)
        self.assertNotIn("evil_inject", result)
        self.assertNotIn("hack", result)
        self.assertIn("suggestions", result)

    def test_empty_dict(self):
        result = ResponseParser.sanitize({})
        self.assertEqual(result, {})

    def test_all_unknown_returns_empty(self):
        result = ResponseParser.sanitize({"foo": 1, "bar": 2})
        self.assertEqual(result, {})

    def test_mixed_keys(self):
        data = {
            "realm_change": "金丹期",
            "mood": "激动",
            "unknown_field": "delete_me",
            "npc_updates": {"赵公明": {"status": "活跃"}}
        }
        result = ResponseParser.sanitize(data)
        self.assertEqual(len(result), 3)
        self.assertNotIn("unknown_field", result)


if __name__ == '__main__':
    unittest.main()
