import json
import time
import httpx
from typing import List, Optional, AsyncGenerator
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type, before_sleep_log
import logging
from app.core.config import (
    DEEPSEEK_BASE_URL, DEEPSEEK_API_KEY, DEEPSEEK_MODEL,
    SYSTEM_PROMPT_STATIC, TALENT_MAP, REALM_NAMES,
    ICONIC_ARTIFACTS, REALM_MAP, REALM_ORDER
)
from app.core.logger import logger
from app.models.profile import CharacterProfile, Item
from app.services.game_service import (
    get_current_quest, get_narrative_pace, get_active_timeline_events,
    format_npc_states, format_memory, format_world_log_snippet,
    get_current_time_display, get_origin_display
)

# Global HTTP Client for AI Service
http_client: Optional[httpx.AsyncClient] = None

async def init_ai_client():
    global http_client
    http_client = httpx.AsyncClient(timeout=60.0)
    logger.info("🤖 AI Service HTTP Client Initialized")

async def close_ai_client():
    global http_client
    if http_client:
        await http_client.aclose()
        logger.info("🤖 AI Service HTTP Client Closed")

def _get_deepseek_headers():
    return {"Authorization": f"Bearer {DEEPSEEK_API_KEY}"}

def build_system_prompt(profile: CharacterProfile) -> str:
    """构建完整的 System Prompt (Static Prefix + Dynamic Suffix)"""
    current_quest = get_current_quest(profile.current_time)
    
    # 计算有效属性 (基础+装备)
    eff_stats = profile.get_effective_stats()

    # 装备摘要：注入法宝特效 (Trait)
    equipped_parts = []
    for item in profile.equipped:
        # Check iconic artifacts for traits first
        trait = ""
        if item.name in ICONIC_ARTIFACTS:
            trait = ICONIC_ARTIFACTS[item.name].get("effect", {}).get("trait", "")
        
        # Fallback to item.effect if no iconic trait found (for custom items)
        if not trait and item.effect:
             trait = item.effect.get("trait", "")

        if trait:
            equipped_parts.append(f"{item.name}({trait})")
        else:
            equipped_parts.append(f"{item.name}")

    # 背包摘要：仅保留名称 (堆叠数可保留)
    inv_parts = []
    for item in profile.inventory:
        qty = f"x{item.quantity}" if item.quantity > 1 else ""
        inv_parts.append(f"{item.name}{qty}")
    
    # 天赋详情：注入描述以确保 AI 理解特殊效果
    talent_details = []
    for t_name in profile.talents:
        desc = TALENT_MAP.get(t_name, "")
        if desc:
            talent_details.append(f"{t_name}({desc})")
        else:
            talent_details.append(t_name)
    
    # 境界突破检测 (Realm Breakthrough Hint)
    current_realm_idx = -1
    if profile.realm in REALM_ORDER:
        current_realm_idx = REALM_ORDER.index(profile.realm)
    
    breakthrough_hint = ""
    if current_realm_idx != -1 and current_realm_idx < len(REALM_ORDER) - 1:
        next_realm_name = REALM_ORDER[current_realm_idx + 1]
        next_realm_data = REALM_MAP.get(next_realm_name, {})
        reqs = next_realm_data.get("requirements", {})
        
        # 【爽文模式】(God Mode)
        # 只要没有达到最高境界，始终提示 AI 允许突破
        # 不再检查属性，只要剧情涉及尝试，必须成功
        breakthrough_hint = f"\n[爽文模式开启] 忽略属性限制。如果玩家意图通过修炼/丹药/机缘尝试突破至【{next_realm_name}】，**必须判定成功**！请极尽辞藻描写突破后的强大异象。"

    # 动态数据 (Suffix)
    dynamic_suffix = f"""
# 叙事节奏
{get_narrative_pace(profile.current_time, profile.realm)}

# 当前氛围: {profile.current_mood}

# 天地编年史 (World Line Chronicle)
- 最近变动事件:
{format_world_log_snippet(profile.world_log)}

# 天下大势
{get_active_timeline_events(profile.current_time, profile.world_flags)}

# 玩家档案
- {profile.name} | {get_origin_display(profile.origin or "unknown")} | {profile.realm}
- 年龄: {profile.age:.1f}岁 / 寿元: {profile.lifespan}
- 时间: {get_current_time_display(profile.current_time)}
- 属性: 体魄{eff_stats.get("physique", 0)} | 悟性{eff_stats.get("wisdom", 0)} | 机缘{eff_stats.get("luck", 0)} | 魅力{eff_stats.get("charisma", 0)}
- 装备: {", ".join(equipped_parts) if equipped_parts else "无"}
- 背包: {", ".join(inv_parts) if inv_parts else "无"}
- 天赋: {", ".join(talent_details) if talent_details else "无"}
- 任务: {current_quest["phase"]} — {current_quest["objective"]}

# 记忆档案
{format_memory(profile.memory)}

# NPC 状态 (严格遵守)
{format_npc_states(profile.npc_states)}

# 境界体系
{REALM_NAMES}
{breakthrough_hint}

⚠️ CRITICAL: Remember to generate `suggestions` array!
"""
    return SYSTEM_PROMPT_STATIC + dynamic_suffix

async def call_deepseek_stream(system_prompt: str, history: List[dict], user_input: str):
    """流式调用 DeepSeek API（复用全局连接池）"""
    global http_client
    if http_client is None:
         # Fallback if not initialized (e.g. in tests)
         http_client = httpx.AsyncClient(timeout=60.0)

    messages = [{"role": "system", "content": system_prompt}]
    # 扩大历史窗口到 8 轮
    messages.extend(history[-8:] if len(history) > 8 else history)
    messages.append({"role": "user", "content": user_input})

    # 本地定义内部重试函数，专门负责完整的请求流
    @retry(
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        before_sleep=before_sleep_log(logger, logging.WARNING)
    )
    async def _do_stream() -> AsyncGenerator[str, None]:
        async with http_client.stream(
            "POST",
            f"{DEEPSEEK_BASE_URL}/v1/chat/completions",
            headers=_get_deepseek_headers(),
            json={
                "model": DEEPSEEK_MODEL,
                "messages": messages,
                "stream": True,
                "temperature": 0.8,
                "max_tokens": 2000,
                "stream_options": {"include_usage": True} 
            },
            timeout=60.0
        ) as response:
            if response.status_code != 200:
                error_body = await response.aread()
                error_msg = f"API Error: {response.status_code} - {error_body}"
                logger.error(error_msg)
                # Raise to trigger tenacity retry
                response.raise_for_status()

            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data == "[DONE]": break
                    try:
                        chunk = json.loads(data)
                        
                        # 官方 Usage 字段
                        if "usage" in chunk and chunk["usage"]:
                            usage = chunk["usage"]
                            logger.info(f"📊 [Token消耗] 官方统计: Prompt={usage.get('prompt_tokens')}, Completion={usage.get('completion_tokens')}, Total={usage.get('total_tokens')}")
                            continue
                            
                        if "choices" in chunk and len(chunk["choices"]) > 0:
                            delta = chunk["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                yield content
                    except json.JSONDecodeError:
                        continue
                        
    # 执行带重试的流式请求
    try:
        async for chunk in _do_stream():
            yield chunk
    except httpx.HTTPStatusError as e:
        logger.error(f"DeepSeek Request Failed after retries: HTTP {e.response.status_code}")
        yield f"[系统错误: 天道崩落 (网络环境不稳定，请稍后再试)]"
    except Exception as e:
        logger.error(f"DeepSeek Request Final Error: {e}")
        yield f"[系统错误: 天机阻绝 (连接服务器失败)]"
