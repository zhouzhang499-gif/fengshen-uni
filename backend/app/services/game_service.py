from typing import Dict, Any, List, Set, Optional
from app.core.config import (
    TALENT_BONUS_MAP, TIMELINE, MAIN_QUESTS, 
    TALENT_MAP, REALM_SYSTEM, REALM_ORDER, 
    ICONIC_ARTIFACTS
)
from app.models.profile import CharacterProfile, Item
from app.core.logger import logger

# --- 辅助函数 ---
def get_current_time_display(months: float) -> str:
    """将总月数转换为帝辛纪年（支持浮点月数）"""
    year = 1 + (int(months) // 12)
    return f"帝辛{year}年"

def get_current_quest(months: float) -> dict:
    """根据时间(月)返回当前主线任务阶段（支持浮点数）"""
    year = 1 + (int(months) // 12)
    if year < 7: return MAIN_QUESTS[1]
    elif year < 15: return MAIN_QUESTS[2]
    elif year < 25: return MAIN_QUESTS[3]
    elif year < 35: return MAIN_QUESTS[4]
    else: return MAIN_QUESTS[5]

def get_origin_display(origin: str) -> str:
    """将 origin 代码转为中文显示"""
    mapping = {
        "chan_jiao": "阐教弟子",
        "jie_jiao": "截教弟子",
        "san_xiu": "散修"
    }
    return mapping.get(origin, origin)

def get_narrative_pace(months: float, realm: str = "凡人") -> str:
    """镜头语言：根据时间和境界返回叙事节奏指令"""
    year = 1 + (int(months) // 12)
    
    # [P2-#8] 高境界直接加速叙事节奏，不受时间限制
    realm_idx = REALM_ORDER.index(realm) if realm in REALM_ORDER else 0
    if realm_idx >= 6:  # 渡劫期以上
        return "【决战节奏】高密度事件。每一步都影响三界命运。史诗感拉满，对话凝练有力。"
    if realm_idx >= 4:  # 元婴期以上
        return "【快节奏】大事件接踵而至。战斗频繁，生死一线。每个选择都有沉重代价。"
    
    # 低境界按时间推进
    if year < 5:
        return "【慢节奏】多描写环境、日常生活、修炼细节。用小事件铺垫世界观。对话轻松，注重氛围营造。"
    elif year < 15:
        return "【中节奏】引入冲突和抉择。NPC 主动找上门，推动剧情。战斗偶发，意义重大。"
    elif year < 25:
        return "【快节奏】大事件接踵而至。战斗频繁，生死一线。每个选择都有沉重代价。"
    else:
        return "【决战节奏】高密度事件。每一步都影响三界命运。史诗感拉满，对话凝练有力。"

def get_active_timeline_events(months: float, flags: Set[str]) -> str:
    """时间轴注入：根据 flags 动态筛选已触发/即将触发的事件"""
    current_year = 1 + (int(months) // 12)
    triggered = []
    upcoming = None
    
    for year in sorted(TIMELINE.keys()):
        # 筛选符合当前 flags 的分支事件
        events = TIMELINE[year]
        selected_event = None
        # 优先匹配有条件的 specialized event
        for evt in events:
            if evt["condition"] and evt["condition"] in flags:
                selected_event = evt
                break
        # 没匹配到特殊条件，则选无条件的 default event
        if not selected_event:
            for evt in events:
                if not evt["condition"]:
                    selected_event = evt
                    break
        
        if not selected_event: continue

        if current_year >= year:
            triggered.append(selected_event)
        elif upcoming is None:
            upcoming = {"year": year, **selected_event}
            
    # 格式化输出
    lines = []
    if triggered:
        lines.append("【已发生大事】")
        for evt in triggered[-3:]: # 只展示最近3条
            lines.append(f"- {evt['event']}: {evt['desc']}")
    
    if upcoming:
        years_left = upcoming["year"] - current_year
        lines.append(f"\n【即将发生】(约{years_left}年后)")
        lines.append(f"- {upcoming['event']}: {upcoming['desc']}")
        
    return "\n".join(lines) if lines else "天道晦涩，未来迷雾重重..."


def format_npc_states(npc_states: dict) -> str:
    """格式化 NPC 状态供 Prompt 注入（含阵营/性格）"""
    lines = []
    # 穷人模式：仅展示最近交互或关系极端的 前 8 名 NPC
    # 排序优先级：最近互动(假设有update_time) > 关系绝对值 > 名字
    # 由于暂无 update_time，仅按关系绝对值排序
    sorted_npcs = sorted(npc_states.items(), key=lambda x: abs(x[1].get("relation", 0)), reverse=True)
    
    for name, state in sorted_npcs[:8]: # Limit to top 8
        status = state.get("status", "未知")
        rel = state.get("relation", 0)
        faction = state.get("faction", "")
        # trait = state.get("trait", "") # Token Saving: Remove Trait if not critical
        faction_str = f"[{faction}]" if faction else ""
        # trait_str = f" 性格:{trait}" if trait else ""
        rel_label = "友" if rel > 20 else "敌" if rel < -20 else "中"
        lines.append(f"{name}{faction_str}({status},好感:{rel}/{rel_label})")
        
    if len(sorted_npcs) > 8:
        lines.append(f"...(另有 {len(sorted_npcs)-8} 名泛泛之交)")
        
    return "\n".join(lines) if lines else "尚未结识任何重要人物。"

def format_memory(memory: dict) -> str:
    """结构化记忆：格式化记忆供 Prompt 注入（含世界影响）"""
    parts = []
    if memory.get("summary"):
        parts.append(f"前情提要: {memory['summary']}")
    if memory.get("events"):
        # 只取最近 5 个事件
        recent = memory["events"][-5:]
        parts.append(f"重要经历: {', '.join(recent)}")
    if memory.get("key_npcs"):
        npc_lines = [f"{n['name']}({n.get('relation','?')})" for n in memory["key_npcs"][-5:]]
        parts.append(f"结识之人: {', '.join(npc_lines)}")
    if memory.get("world_impact"):
        # 展示玩家对世界的影响
        impacts = memory["world_impact"][-3:]
        parts.append(f"世界影响: {', '.join(impacts)}")
    return "\n".join(parts) if parts else ""

def format_world_log_snippet(world_log: List[Dict[str, Any]]) -> str:
    """格式化最近的世界线变动记录"""
    if not world_log:
        return "尚无重大因果变动，历史按原定轨迹前行。"
    
    lines = []
    # 只取最近 3 条
    for entry in world_log[-3:]:
        lines.append(f"- {entry.get('time', '未知时间')}: {entry.get('event', '未知事件')}")
    return "\n".join(lines)



def apply_talent_passives(profile: CharacterProfile, final_state: dict, client_id: str):
    """处理天赋的被动/周期效果"""
    # "天妒英才" — 寿元流逝变快：每经历2年(24个月)，额外扣除3年寿元
    if "天妒英才" in profile.talents:
        # 简单判定：借用 interaction_count 作为回合计数，或者直接检查时间？
        # 用户说 "每两年扣3年"，这里我们用 interaction_count 模拟周期性触发，或者每次时间流逝时额外扣？
        # 为了符合 "流逝变快" 的描述，我们在每次时间增加时，额外扣除寿命更合理。
        # 但这里是 apply_talent_passives，通常是回合结束结算。
        # 让我们按回合制模拟：每 5 回合额外扣 1 年寿命？
        # 或者按用户原话 "每两年扣3年" -> 意味着寿命消耗倍率是 (2+3)/2 = 2.5倍？
        # 我们用一个显性的扣除事件来表达 "天谴" 感：
        # 每当时间积累超过 24 个月，触发一次 "天人五衰" 扣除 3 年。
        # 既然这里没法存上次触发时间，我们简化为：每 24 回合触发一次扣除 3 年 (假设1回合=1个月)。
        if profile.interaction_count > 0 and profile.interaction_count % 24 == 0:
            deduct = 3
            profile.lifespan -= deduct
            final_state["lifespan"] = profile.lifespan # Inform frontend
            logger.info(f"[{client_id}] 天妒英才触发: 寿元-{deduct}年")
            # 可以在 world_log 加一条记录
            profile.world_log.append({"event": "天妒英才", "time": get_current_time_display(profile.current_time), "desc": "天道不容，寿元无端流逝"})
    
    # "仙缘深厚" — 首次交互时赠送 SR 法宝
    if "仙缘深厚" in profile.talents and profile.interaction_count == 1:
        # 赠送聚宝盆 (每日产出微量资源，象征性宝物)
        gift = Item(name="聚宝盆", type="法宝", desc="SR级宝物，每回合有概率发现微量机缘", quantity=1)
        profile.inventory.append(gift)
        final_state.setdefault("new_items", []).append({"name": "聚宝盆", "type": "法宝", "desc": "SR级宝物，每回合有概率发现微量机缘", "quantity": 1})
        logger.info(f"[{client_id}] 仙缘深厚触发: 获得聚宝盆")

def parse_cn_num(s: str) -> int:
    """解析中文数字字符串, 如 '二十五' -> 25, '三百' -> 300, '三千' -> 3000"""
    _cn_base = {"一":1,"二":2,"两":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10}
    
    if s.isdigit():
        return int(s)
    
    total = 0
    cur = 0
    for ch in s:
        if ch == '万':  # [E4] 支持万单位
            total += (cur or 1) * 10000
            cur = 0
        elif ch == '千':
            total += (cur or 1) * 1000
            cur = 0
        elif ch == '百':
            total += (cur or 1) * 100
            cur = 0
        elif ch == '十':
            total += (cur or 1) * 10
            cur = 0
        elif ch in _cn_base:
            cur = _cn_base[ch]
    total += cur
    return total if total > 0 else 1
