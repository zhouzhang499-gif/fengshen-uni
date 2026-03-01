
from app.core.config import REALM_ORDER
import re

def _apply_heuristic_fallback(text: str, state: dict):
    # Mocking the updated function from chat_handler.py
    for realm_name in REALM_ORDER[1:]:
             if realm_name in text:
                 # 1. Clear success signal
                 if re.search(f"(成功|终于|顺利|已|晋升|踏入).*?突破.*?{realm_name}", text):
                     state.setdefault("realm_change", realm_name)
                     break
                 # 2. Weak match, excluding negatives
                 if "突破" in text:
                     negatives = ["尝试", "试图", "准备", "未能", "失败", "差", "可惜", "未", "难"]
                     if not any(neg in text for neg in negatives):
                        state.setdefault("realm_change", realm_name)
                        break

def test_heuristic():
    # Test case 1: Successful breakthrough
    text1 = "经过一夜苦修，你终于突破 到了 金丹期！"
    state1 = {}
    _apply_heuristic_fallback(text1, state1)
    print(f"Case 1 (Success): {state1}")

    # Test case 2: Failed breakthrough
    text2 = "可惜，虽然尝试 突破 金丹期，但最终心魔作借，功亏一篑。"
    state2 = {}
    _apply_heuristic_fallback(text2, state2)
    print(f"Case 2 (Failure): {state2}")

    # Test case 3: Just mentioning it
    text3 = "你听说金丹期修士可以御剑飞行，心向往之。"
    state3 = {}
    _apply_heuristic_fallback(text3, state3)
    print(f"Case 3 (Mention): {state3}")

if __name__ == "__main__":
    test_heuristic()
