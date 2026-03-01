import sys
import os
import asyncio

sys.path.append(os.path.join(os.getcwd(), 'backend'))

async def verify_ai_service():
    try:
        from app.services.ai_service import build_system_prompt
        from app.models.profile import CharacterProfile
        
        print("✅ AI Service import successful.")
        
        p = CharacterProfile()
        prompt = build_system_prompt(p)
        print(f"System Prompt Length: {len(prompt)}")
        assert "# 叙事节奏" in prompt
        assert "# 境界体系" in prompt
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(verify_ai_service())
