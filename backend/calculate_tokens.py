import asyncio
import sys
import os
from pathlib import Path

# Add backend to sys.path
# If running from root: python backend/calculate_tokens.py
# __file__ is backend/calculate_tokens.py
# parent is backend/
sys.path.append(str(Path(__file__).parent.resolve()))

from app.services.ai_service import build_system_prompt
from app.models.profile import CharacterProfile, Item

def calculate():
    # 1. Mock Profile
    profile = CharacterProfile(
        name="李火旺",
        id="test_id",
        created_at=1234567890,
        updated_at=1234567890,
        hp=100, max_hp=100,
        level=1, exp=0,
        stats={"physique": 50, "wisdom": 60, "luck": 80, "charisma": 90},
        talents=["天妒英才", "仙缘深厚", "道法自然", "剑心通明"], # 4 Talents
        inventory=[Item(name="桃木剑", type="武器", quantity=1), Item(name="辟谷丹", type="丹药", quantity=10)],
        equipped=[Item(name="道袍", type="防具", quantity=1, effect={"physique": 5})],
        npc_states={
            "姜子牙": {"status": "钓鱼中", "relation": 50, "faction": "阐教"},
            "申公豹": {"status": "游荡", "relation": -20, "faction": "截教"},
            "哪吒": {"status": "玩水", "relation": 10},
        },
        memory={"events": ["初入修仙界", "获得桃木剑", "遭遇申公豹"], "summary": "李火旺初出茅庐..."},
        world_log=[{"time": "帝辛1年", "event": "哪吒闹海", "divergence": 0.5}],
        current_time=12,
        current_mood="迷茫",
        world_flags={"saved_ao_bing"}
    )

    # 2. Build System Prompt (Input Context)
    sys_prompt = build_system_prompt(profile)
    sys_len = len(sys_prompt)
    
    # 3. History Window (8 turns, approx 200 chars User + 500 chars AI = 700 chars/turn)
    # This is a Rough Estimate
    one_turn_history = 700 
    history_len = one_turn_history * 8

    # 4. Input User Action
    user_input = "我去陈塘关看看"
    input_len = len(user_input)

    # 5. Output Response (Approx 550 chars)
    output_len = 550

    total_input_chars = sys_len + history_len + input_len
    total_output_chars = output_len

    # DeepSeek Token Ratio (approx 0.6-0.8 for pure text, but 1.3-1.5 for dense Chinese)
    # Let's use 1.3 as a conservative safety margin for Chinese.
    TRANS_RATE = 1.3 

    input_tokens = int(total_input_chars * TRANS_RATE)
    output_tokens = int(total_output_chars * TRANS_RATE)
    
    print(f"--- Token Usage Estimation (Approximation) ---")
    print(f"[System Prompt]: {sys_len} chars (~{int(sys_len * TRANS_RATE)} tokens)")
    print(f"[History (8 turns)]: {history_len} chars (~{int(history_len * TRANS_RATE)} tokens)")
    print(f"[User Input]: {input_len} chars")
    print(f"-------------------------------------------")
    print(f"TOTAL INPUT: ~{input_tokens} tokens")
    print(f"TOTAL OUTPUT: ~{output_tokens} tokens")
    print(f"TOTAL PER TURN: ~{input_tokens + output_tokens} tokens")
    
    # Cost (DeepSeek V3 Standard: Input $0.05/1M, Output $0.20/1M - Hypothetical prices, check actuals)
    # DeepSeek API (approx): Input 1元/百万, Output 2元/百万 (RMB)
    cost_per_1k_turns_rmb = ((input_tokens / 1000000 * 1.0) + (output_tokens / 1000000 * 2.0)) * 1000
    print(f"-------------------------------------------")
    print(f"Cost per 1000 turns: ~{cost_per_1k_turns_rmb:.2f} RMB (Using DeepSeek pricing)")

if __name__ == "__main__":
    calculate()
