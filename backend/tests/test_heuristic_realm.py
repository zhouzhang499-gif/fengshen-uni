import re
import unittest

# Define standard realms for testing logic isolated from config
REALM_ORDER = ['凡人', '炼气期', '筑基期', '金丹期', '元婴期', '化神期', '渡劫期', '大乘期']

class TestHeuristicRealm(unittest.TestCase):
    def test_regex_matching(self):
        """Test the heuristic regex logic with self-contained definitions"""
        
        # Copied logic from GameLogicEngine.apply_heuristic_fallback
        def detect_realm(text):
            for realm_name in REALM_ORDER[1:]:
                # Generate short name
                short_name = realm_name.replace("期", "")
                
                if short_name in text:
                    # Indirect check
                    indirect = ["听说", "听闻", "传闻", "据说", "他人", "旁人", "那人", "此人"]
                    if any(ind in text for ind in indirect):
                        continue

                    # 1. Strong Match A: Direct Verbs
                    if re.search(f"(?:晋升|踏入|步入|成就|修成|证得|成为|变为|已是|已然是).*?{short_name}", text):
                        return realm_name
                    
                    # 2. Strong Match B: Success + Break
                    if re.search(f"(?:成功|终于|顺利|已).*?突破.*?{short_name}", text):
                        return realm_name
                    
                    # 3. Weak match
                    if "突破" in text:
                         negatives = ["尝试突破", "试图突破", "准备突破", "未能突破", "突破失败"]
                         if not any(neg in text for neg in negatives):
                             return realm_name
            return None

        # Test Cases
        cases = [
            ("经过一夜苦修，你只觉丹田发热，终于成功突破至炼气后期！", "炼气期"),
            ("你感到瓶颈松动，顺利踏入筑基初期。", "筑基期"),
            ("你尝试突破炼气后期，但可惜失败了。", None),
            ("听说那李明天已经突破到了元婴期。", None),
            ("你运转周天，只觉浑身舒泰，已然是筑基中期修为了。", "筑基期"), 
            ("随着灵气灌注，你感到境界松动，轰的一声，突破到了金丹后期！", "金丹期"),
            ("一朝顿悟，直接晋升为化神老怪！", "化神期"),
        ]

        for text, expected in cases:
            # print(f"Testing: {text}")
            result = detect_realm(text)
            self.assertEqual(result, expected, f"Failed for: {text} -> Got {result}, Expected {expected}")

if __name__ == '__main__':
    unittest.main()
