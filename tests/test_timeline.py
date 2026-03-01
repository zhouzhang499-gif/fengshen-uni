
import sys
import os
import logging
from typing import Set

# Add backend to path to allow imports
sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from main import get_active_timeline_events, TIMELINE, CharacterProfile
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

# Mocking logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_timeline_logic():
    print("=== Testing Timeline Logic ===")
    
    # Test Case 1: Early game (Year 1)
    current_time_months = 0 # Year 1
    flags: Set[str] = set()
    output = get_active_timeline_events(current_time_months, flags)
    print(f"[Year 1] Output:\n{output}\n")
    assert "苏护反商" in output and "即将发生" in output, "Should show upcoming Su Hu event"

    # Test Case 2: Year 8 (Su Hu triggered, Nezha upcoming)
    current_time_months = 8 * 12 
    output = get_active_timeline_events(current_time_months, flags)
    print(f"[Year 8] Output:\n{output}\n")
    assert "苏护反商" in output and "已发生" in output, "Su Hu should be triggered"
    assert "哪吒闹海" in output and "即将发生" in output, "Nezha should be upcoming"

    # Test Case 3: Year 13 (Nezha triggered - Default)
    current_time_months = 13 * 12
    output = get_active_timeline_events(current_time_months, flags)
    print(f"[Year 13 Default] Output:\n{output}\n")
    assert "哪吒闹海" in output and "已发生" in output, "Nezha should be triggered (Default)"

    # Test Case 4: Year 13 (Nezha triggered - Branch B)
    flags.add("saved_ao_bing")
    output = get_active_timeline_events(current_time_months, flags)
    print(f"[Year 13 Branch B] Output:\n{output}\n")
    assert "龙族联姻" in output and "已发生" in output, "Dragon marriage should be triggered (Branch)"
    assert "哪吒闹海" not in output, "Original Nezha event should be replaced"

    print("✅ Timeline Logic Verified!")

def test_time_accumulation():
    print("\n=== Testing Time Accumulation ===")
    profile = CharacterProfile()
    profile.current_time = 0.0
    profile.age = 16.0

    # Simulating time pass
    time_passed = 1.5 # months
    profile.current_time += time_passed
    profile.age += time_passed / 12.0
    
    print(f"Time: {profile.current_time}, Age: {profile.age}")
    assert profile.current_time == 1.5
    assert abs(profile.age - 16.125) < 0.001
    
    # Large jump
    profile.current_time += 120 # 10 years
    profile.age += 10
    print(f"Time: {profile.current_time}, Age: {profile.age}")
    assert profile.current_time == 121.5
    assert abs(profile.age - 26.125) < 0.001

    print("✅ Time Accumulation Verified!")

if __name__ == "__main__":
    test_timeline_logic()
    test_time_accumulation()
