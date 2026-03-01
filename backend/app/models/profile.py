from typing import List, Dict, Any, Optional, Set
from pydantic import BaseModel, Field
from app.core.config import ICONIC_ARTIFACTS

class Item(BaseModel):
    """通用物品模型：法宝/丹药/材料/任务物品"""
    name: str
    type: str = "其他"   # 法宝/丹药/材料/任务物品/其他
    desc: str = ""       # 描述
    quantity: int = 1
    rarity: str = "N"       # N/R/SR/SSR/UR
    effect: Dict[str, Any] = Field(default_factory=dict) # {"combat": 10, "trait": "眩晕"}

class CharacterProfile(BaseModel):
    name: str = "无名氏"
    realm: str = "凡人"
    origin: Optional[str] = "unknown"
    stats: Dict[str, int] = Field(default_factory=dict)
    talents: List[str] = Field(default_factory=list)
    talent_buffs: List[str] = Field(default_factory=list)  # 天赋buff名列表
    interaction_count: int = 0
    inventory: List[Item] = Field(default_factory=list)
    summary: str = ""
    # === 时间系统 ===
    age: float = 16.0       # 当前年龄
    lifespan: int = 100     # 寿元
    current_time: float = 0.0   # 当前时间 (月，支持小数)，0 = 帝辛元年一月
    # === 叙事引擎新增字段 ===
    current_mood: str = "平静"  # 情绪系统
    memory: dict = Field(default_factory=lambda: {
        "key_npcs": [],       # [{"name": "赵公明", "relation": "师父", "status": "存活"}]
        "events": [],         # ["拜师截教", "获得定海珠"]
        "world_impact": [],   # ["殷商好感+30"]
        "summary": ""         # 前情提要
    })
    # === 蝴蝶效应 (Legacy) ===
    world_flags: Set[str] = Field(default_factory=set)  # 世界因果标记 {saved_ao_bing, ...}
    # === [NEW] 天地编年史 (World Line Chronicle) ===
    world_log: List[Dict[str, Any]] = Field(default_factory=list) # [{"event": "哪吒未杀敖丙", "time": "帝辛12年", "type": "deviation"}]
    equipped: List[Item] = Field(default_factory=list)  # 当前装备

    def get_effective_stats(self) -> Dict[str, int]:
        """计算最终属性 (基础+装备)"""
        final = self.stats.copy()
        for item in self.equipped:
            if item.effect:
                for k, v in item.effect.items():
                    if isinstance(v, (int, float)):
                        final[k] = final.get(k, 0) + int(v)
        return final

    npc_states: Dict[str, dict] = Field(default_factory=lambda: {
        "赵公明": {"status": "未相遇", "relation": 0, "faction": "截教", "trait": "豪爽重义，护短"},
        "姜子牙": {"status": "未相遇", "relation": 0, "faction": "阐教", "trait": "隐忍谋略，大器晚成"},
        "哪吒":   {"status": "未相遇", "relation": 0, "faction": "阐教", "trait": "暴烈刚直，羉恶如仇"},
        "申公豹": {"status": "未相遇", "relation": 0, "faction": "截教", "trait": "阴险多变，巧言令色"},
        "比干":   {"status": "未相遇", "relation": 0, "faction": "殷商", "trait": "忠贞不二，七窍玲珑心"},
    })
