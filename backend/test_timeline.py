import sys
import os

# Add current directory to path so we can import main
sys.path.append(os.getcwd())

from main import get_active_timeline_events, TIMELINE

def test_timeline_logic():
    print("Testing Dynamic Timeline Logic...\n")

    # Case 1: Standard Event (Year 7)
    print("Case 1: Year 7 (No Flags)")
    # 7 years = 84 months. let's say 80 months (Year 7 starts at Month 73)
    months = 80 
    flags = set()
    result = get_active_timeline_events(months, flags)
    print(f"Result:\n{result}\n")
    assert "苏护反商" in result, "Year 7 should trigger 苏护反商"

    # Case 2: Year 12 Default (No Flags)
    print("Case 2: Year 12 (No Flags)")
    # 12 years = 144 months
    months = 140 # Year 12
    flags = set()
    result = get_active_timeline_events(months, flags)
    print(f"Result:\n{result}\n")
    assert "哪吒闹海" in result, "Year 12 default should be 哪吒闹海"
    assert "龙族联姻" not in result

    # Case 3: Year 12 Conditional (With 'saved_ao_bing')
    print("Case 3: Year 12 (With 'saved_ao_bing')")
    months = 140
    flags = {"saved_ao_bing"}
    result = get_active_timeline_events(months, flags)
    print(f"Result:\n{result}\n")
    assert "龙族联姻" in result, "Year 12 with flag should be 龙族联姻"
    assert "哪吒闹海" not in result

    print("✅ All tests passed!")

if __name__ == "__main__":
    try:
        test_timeline_logic()
    except AssertionError as e:
        print(f"❌ Test Failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
