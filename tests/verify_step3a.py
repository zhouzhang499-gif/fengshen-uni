import sys
import os

sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from app.services.game_service import get_current_time_display, get_current_quest
    from app.models.profile import CharacterProfile
    
    print("✅ Game Service import successful.")
    
    t = get_current_time_display(14)
    print(f"Time (14 months): {t}")
    assert t == "帝辛2年"
    
    q = get_current_quest(14)
    print(f"Quest: {q['phase']}")
    assert q['phase'] == "卷入大势"
    
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Verification failed: {e}")
    sys.exit(1)
