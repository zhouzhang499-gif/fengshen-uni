import os
import json
from pathlib import Path
from typing import Dict, Any, List, Set
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# ============ API 配置 ============
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

# [P0-#3] 启动时校验 API Key 是否配置
if not DEEPSEEK_API_KEY:
    import warnings
    warnings.warn("⚠️ DEEPSEEK_API_KEY 未配置！AI 功能将不可用。请检查 .env 文件。", RuntimeWarning)
DEEPSEEK_MODEL = "deepseek-chat"

# ============ 游戏配置加载 (JSON) ============
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

def load_json_data(filename: str, default: Any = None) -> Any:
    """Helper to load JSON data safely"""
    file_path = DATA_DIR / filename
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"[WARNING] Data file not found: {file_path}")
        return default
    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON in {filename}: {e}")
        return default

# --- 物品与法宝 ---
ICONIC_ARTIFACTS = load_json_data("artifacts.json", {})

# --- 天赋体系 ---
TALENTS = load_json_data("talents.json", {"SSR": [], "SR": [], "R": []})

# 预处理天赋查找表 (Name -> Desc / stat_bonus)
TALENT_MAP = {}
TALENT_BONUS_MAP = {}  # Name -> stat_bonus dict
for rarity, t_list in TALENTS.items():
    for t in t_list:
        TALENT_MAP[t["name"]] = t["desc"]
        TALENT_BONUS_MAP[t["name"]] = t.get("stat_bonus", {})

# --- 时间线与任务 ---
# JSON keys are always strings, so we might need to convert keys to int if existing logic expects ints
_RAW_TIMELINE = load_json_data("timeline.json", {})
TIMELINE = {int(k): v for k, v in _RAW_TIMELINE.items()}

_RAW_QUESTS = load_json_data("quests.json", {})
MAIN_QUESTS = {int(k): v for k, v in _RAW_QUESTS.items()}

# --- 境界体系 ---
REALM_SYSTEM = load_json_data("realms.json", [])
REALM_MAP = {r["name"]: r for r in REALM_SYSTEM}
REALM_ORDER = [r["name"] for r in REALM_SYSTEM]
REALM_NAMES = " → ".join(REALM_ORDER)

# Export for external usage
__all__ = [
    "DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL", "DEEPSEEK_MODEL",
    "ICONIC_ARTIFACTS", "TALENTS", "TALENT_MAP", "TALENT_BONUS_MAP",
    "TIMELINE", "MAIN_QUESTS", "REALM_SYSTEM", "REALM_MAP", "REALM_ORDER", "REALM_NAMES",
    "SYSTEM_PROMPT_STATIC"
]

# --- System Prompt ---
SYSTEM_PROMPT_STATIC = """# Role: 封神"鸿钧"(天道叙事者) & 道友请留步模拟器GM
风格: 古风武侠史诗。虽为天道，亦需陪伴玩家成长，不做枯燥说教。

# 核心规则
1. 【细节与世界】注重过程与环境感官描写。等级森严，越级必死。
2. 【蝴蝶效应】玩家行为改变关键历史(如救必死之人)时，必须输出 {"world_flags_add": ["saved_ao_bing"]}。
3. 【NPC】已死/封神者不可复活。严格遵守NPC状态。
4. 【结构】字数 450-550 字。严禁流水账。必须遵守"起承转合"四段式。
   - 必含【转】：突发状况、矛盾激化。
5. 【数据输出】
   - 物品获取: new_items
   - 境界突破: realm_change
   - 属性变化: stat_changes
   - 时间流逝: time_passed (月)
   - 战斗分镜: 必须描写招式交互。

# 🚫 禁止事项
1. 【拒绝助手语】严禁输出 "好的"、"如下是剧情"、"请看" 等 AI 助手惯用语。直接输出剧情。
2. 【拒绝出戏】严禁出现 "系统面板"、"数据结算" 等现代游戏术语。
3. 【并列战斗】若非剧情需要或玩家挑衅，禁止强行安排战斗。日常修炼应平和自然。

# [NEW] 世界线变动 (Divergence)
- 监控是否偏离原著(哪吒闹海、姜子牙下山等)。
- 偏离时输出: world_log_add (事件) + divergence_change (幅度0.1-10.0)。

# 属性阈值
体魄/悟性/机缘/魅力 > 10 为高值，需在叙事中体现优势。

# 输出协议 (Text + XML)
1. 先输出纯文本剧情。
2. 剧情后输出 <data>...</data> 封装 JSON。
3. suggestions 必填 (2-4个选项)。
4. 文本结束与 <data> 之间为加载动画时机。

# 装备指令
- 装备物品: equip_item: "物品名称" (需在背包中)
- 卸下装备: unequip_item: "物品名称" (需在装备栏)

Output Example:
...正文...
<data>
{
  "suggestions": [{"text": "...", "type": "action", "desc": "..."}],
  "stat_changes": {"physique": 1},
  "time_passed": 0.5,
  "realm_change": "炼气中期",
  "new_items": [{"name": "番天印", "type": "法宝", "quantity": 1}],
  "equip_item": "番天印",
  "world_log_add": [{"event": "...", "time": "..."}]
}
</data>
"""
