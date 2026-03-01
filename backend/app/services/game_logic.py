"""
GameLogicEngine — 游戏状态变更引擎

从 ChatHandler 中提取，专注于 Profile 数值变更逻辑。
ChatHandler 负责网络交互，GameLogicEngine 负责纯业务逻辑。
"""
import re
from typing import Dict, Any

from app.core.logger import logger
from app.core.config import REALM_ORDER, REALM_MAP, ICONIC_ARTIFACTS
from app.models.profile import CharacterProfile, Item
from app.services.game_service import (
    apply_talent_passives,
    parse_cn_num,
    get_current_time_display
)


class GameLogicEngine:
    """纯游戏逻辑引擎，无网络 I/O 依赖"""

    def __init__(self, device_id: str):
        self.device_id = device_id

    # ========== 主入口 ==========

    def apply(self, profile: CharacterProfile, final_state: dict) -> None:
        """应用所有游戏逻辑到 profile，同时更新 final_state 供前端消费"""
        self._apply_memory(profile, final_state)
        self._apply_mood(profile, final_state)
        self._apply_npc(profile, final_state)
        self._apply_world_flags(profile, final_state)
        self._apply_world_log(profile, final_state)
        self._apply_time(profile, final_state)
        self._apply_realm(profile, final_state)
        self._apply_stats(profile, final_state)
        self._apply_items(profile, final_state)
        self._apply_equipment(profile, final_state)

        # 重算有效属性
        # 最终同步属性状态
        final_state["stats"] = profile.stats
        final_state["effective_stats"] = profile.get_effective_stats()

        # 天赋被动结算
        apply_talent_passives(profile, final_state, self.device_id)

    # ========== 各子模块（每个独立 try/except 隔离） ==========

    def _apply_memory(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E9] Memory — 类型安全更新"""
        try:
            if "memory" in final_state:
                mem = final_state.pop("memory")
                if isinstance(mem, dict):
                    profile.memory.update(mem)
                # 非 dict 类型静默忽略，防止 format_memory 崩溃
        except Exception as e:
            logger.error(f"[{self.device_id}] Memory 更新异常: {e}")

    def _apply_mood(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E7] Mood 更新"""
        try:
            if "mood" in final_state:
                profile.current_mood = final_state.pop("mood")
                final_state["current_mood"] = profile.current_mood
        except Exception as e:
            logger.error(f"[{self.device_id}] Mood 更新异常: {e}")

    def _apply_npc(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E1/E7/E8] NPC Updates — 类型防御 + relation clamp"""
        try:
            if "npc_updates" in final_state:
                npc_updates = final_state.pop("npc_updates")
                if isinstance(npc_updates, dict):
                    for npc_name, update in npc_updates.items():
                        if not isinstance(update, dict):  # [E8]
                            continue
                        if npc_name in profile.npc_states:
                            if "status" in update:
                                profile.npc_states[npc_name]["status"] = update["status"]
                            if "relation_change" in update:
                                # [E1] relation 类型安全 + 边界 clamp
                                try:
                                    delta = int(update["relation_change"])
                                except (ValueError, TypeError):
                                    delta = 0
                                delta = max(-20, min(20, delta))  # 单次 ±20
                                new_rel = profile.npc_states[npc_name]["relation"] + delta
                                profile.npc_states[npc_name]["relation"] = max(-100, min(100, new_rel))
                        else:
                            # 新 NPC 也做 clamp
                            raw_rel = update.get("relation_change", 0)
                            try:
                                rel = max(-100, min(100, int(raw_rel)))
                            except (ValueError, TypeError):
                                rel = 0
                            profile.npc_states[npc_name] = {
                                "status": update.get("status", "已相遇"),
                                "relation": rel
                            }
                    final_state["npc_states"] = profile.npc_states
        except Exception as e:
            logger.error(f"[{self.device_id}] NPC 更新异常: {e}")

    def _apply_world_flags(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E3/E7] World Flags — 类型过滤"""
        try:
            if "world_flags_add" in final_state:
                flags = final_state.pop("world_flags_add")
                if isinstance(flags, list):
                    for f in flags:
                        if isinstance(f, str) and len(f) < 50:  # [E3]
                            profile.world_flags.add(f)
                    final_state["world_flags"] = list(profile.world_flags)
        except Exception as e:
            logger.error(f"[{self.device_id}] World Flags 更新异常: {e}")

    def _apply_world_log(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E7] World Log 追加 + 截断"""
        try:
            if "world_log_add" in final_state:
                logs = final_state.get("world_log_add")
                if isinstance(logs, list):
                    profile.world_log.extend(logs)
                    if len(profile.world_log) > 50:
                        profile.world_log = profile.world_log[-50:]
        except Exception as e:
            logger.error(f"[{self.device_id}] World Log 更新异常: {e}")

    def _apply_time(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E6/E7] Time & Age — 上限保护"""
        try:
            time_passed = final_state.get("time_passed", 0.5)
            try:
                time_passed = float(time_passed)
            except (ValueError, TypeError):
                time_passed = 0.5
            time_passed = max(0, min(120, time_passed))  # [E6] 最多 10 年/回合

            if time_passed > 0:
                profile.current_time += time_passed
                profile.age += time_passed / 12.0

                final_state["current_time_display"] = get_current_time_display(profile.current_time)
                final_state["current_time"] = profile.current_time
                final_state["age"] = round(profile.age, 1)

                if profile.age >= profile.lifespan:
                    final_state["game_over"] = True
                    logger.info(f"[{self.device_id}] 寿元耗尽")
        except Exception as e:
            logger.error(f"[{self.device_id}] Time 更新异常: {e}")

    def _apply_realm(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E5] 境界变更 + 降级保护"""
        try:
            if "realm_change" not in final_state:
                return

            raw_new_realm = final_state.pop("realm_change")

            # 模糊匹配 & 正规化
            normalized_realm = raw_new_realm
            if "练气" in normalized_realm:
                normalized_realm = normalized_realm.replace("练气", "炼气")

            if normalized_realm not in REALM_ORDER:
                for std_realm in REALM_ORDER:
                    if (len(std_realm) >= 2 and std_realm in normalized_realm) or \
                       (len(normalized_realm) >= 2 and normalized_realm in std_realm):
                        normalized_realm = std_realm
                        break

            if normalized_realm in REALM_ORDER:
                old_realm = profile.realm
                old_idx = REALM_ORDER.index(old_realm) if old_realm in REALM_ORDER else -1
                new_idx = REALM_ORDER.index(normalized_realm)

                # [E5] 境界降级保护
                if new_idx <= old_idx:
                    logger.warning(
                        f"[{self.device_id}] 拒绝境界降级: "
                        f"{old_realm}(idx={old_idx}) → {normalized_realm}(idx={new_idx})"
                    )
                else:
                    # 应用寿元加成
                    realm_data = REALM_MAP.get(normalized_realm, {})
                    bonus = realm_data.get("lifespan_bonus", 0)
                    if bonus > 0:
                        profile.lifespan += bonus
                        final_state["lifespan"] = profile.lifespan
                        logger.info(f"[{self.device_id}] 寿元增加: +{bonus} (突破至 {normalized_realm})")

                    profile.realm = normalized_realm
                    final_state["realm"] = normalized_realm
                    final_state["realm_up"] = {"old": old_realm, "new": normalized_realm}
                    logger.info(f"[{self.device_id}] 境界突破: {old_realm} → {normalized_realm}")
            else:
                logger.warning(f"[{self.device_id}] 忽略无效境界: {raw_new_realm}")
        except Exception as e:
            logger.error(f"[{self.device_id}] Realm 更新异常: {e}")

    def _apply_stats(self, profile: CharacterProfile, final_state: dict) -> None:
        """[E2/E7] Stats — 类型安全 + clamp ±10 + 下限 0"""
        try:
            if "stat_changes" in final_state:
                changes = final_state.pop("stat_changes")
                if isinstance(changes, dict):
                    up_list = []
                    for k, v in changes.items():
                        if k in profile.stats:
                            try:
                                delta = int(v)
                            except (ValueError, TypeError):
                                continue  # [E2]
                            delta = max(-10, min(10, delta))
                            profile.stats[k] = max(0, profile.stats[k] + delta)
                            up_list.append({"stat": k, "delta": delta})
                    if up_list:
                        final_state["stat_up"] = up_list
        except Exception as e:
            logger.error(f"[{self.device_id}] Stats 更新异常: {e}")

    def _apply_items(self, profile: CharacterProfile, final_state: dict) -> None:
        """[P1-#4] 法宝特效增强（不修改 inventory）"""
        try:
            if "new_items" not in final_state:
                return
            raw_items = final_state.get("new_items")
            if isinstance(raw_items, list):
                enhanced = []
                for item_data in raw_items:
                    if isinstance(item_data, dict) and "name" in item_data:
                        if item_data["name"] in ICONIC_ARTIFACTS:
                            item_data = {**item_data, **ICONIC_ARTIFACTS[item_data["name"]]}
                        enhanced.append(item_data)
                if enhanced:
                    final_state["new_items"] = enhanced
        except Exception as e:
            logger.error(f"[{self.device_id}] Items 更新异常: {e}")

    def _apply_equipment(self, profile: CharacterProfile, final_state: dict) -> None:
        """装备 / 卸装逻辑"""
        try:
            equipment_changed = False

            # 1. Equip
            if "equip_item" in final_state:
                target_name = final_state.pop("equip_item")
                MAX_EQUIP_SLOTS = 3
                if len(profile.equipped) >= MAX_EQUIP_SLOTS:
                    logger.warning(
                        f"[{self.device_id}] 装备栏已满 "
                        f"({len(profile.equipped)}/{MAX_EQUIP_SLOTS})，无法装备 {target_name}"
                    )
                else:
                    item_to_equip = next((i for i in profile.inventory if i.name == target_name), None)
                    if item_to_equip:
                        if item_to_equip.quantity > 1:
                            item_to_equip.quantity -= 1
                        else:
                            profile.inventory.remove(item_to_equip)
                        equipped_copy = item_to_equip.model_copy()
                        equipped_copy.quantity = 1
                        profile.equipped.append(equipped_copy)
                        equipment_changed = True
                        logger.info(f"[{self.device_id}] 装备物品: {target_name}")

            # 2. Unequip
            if "unequip_item" in final_state:
                target_name = final_state.pop("unequip_item")
                item_to_unequip = next((i for i in profile.equipped if i.name == target_name), None)
                if item_to_unequip:
                    profile.equipped.remove(item_to_unequip)
                    existing_inv = next((i for i in profile.inventory if i.name == target_name), None)
                    if existing_inv:
                        existing_inv.quantity += 1
                    else:
                        profile.inventory.append(item_to_unequip)
                    logger.info(f"[{self.device_id}] 卸下物品: {target_name}")
                    equipment_changed = True

            # 同步给前端
            if equipment_changed:
                final_state["equipped_sync"] = [item.model_dump() for item in profile.equipped]
                final_state["inventory_sync"] = [item.model_dump() for item in profile.inventory]
        except Exception as e:
            logger.error(f"[{self.device_id}] Equipment 更新异常: {e}")

    # ========== 启发式兜底 ==========

    def apply_heuristic_fallback(self, text: str, state: dict) -> None:
        """当 JSON 解析失败时，用正则从叙事文本中提取时间/境界信息"""
        if "time_passed" not in state:
            time_match = re.search(r'([一二两三四五六七八九十百\d]+)\s*年', text)
            month_match = re.search(r'([一二两三四五六七八九十\d]+)\s*个?月', text)

            if time_match:
                years = parse_cn_num(time_match.group(1))
                state.setdefault("time_passed", years * 12)
            elif month_match:
                months = parse_cn_num(month_match.group(1))
                state.setdefault("time_passed", months)
            else:
                state.setdefault("time_passed", 0.5)

        # 境界突破启发式匹配
        # 境界突破启发式匹配
        for realm_name in REALM_ORDER[1:]:
            # Generate short name (e.g. "金丹期" -> "金丹")
            short_name = realm_name.replace("期", "")
            
            if short_name in text:
                # 排除他人间接描述
                indirect = ["听说", "听闻", "传闻", "据说", "他人", "旁人", "那人", "此人"]
                if any(ind in text for ind in indirect):
                    continue

                # 1. Strong Match A: Direct Verbs (晋升/踏入/成为/已是)
                if re.search(f"(?:晋升|踏入|步入|成就|修成|证得|成为|变为|已是|已然是).*?{short_name}", text):
                    state.setdefault("realm_change", realm_name)
                    break
                
                # 2. Strong Match B: Success Adverb + Break (终于/成功...突破)
                if re.search(f"(?:成功|终于|顺利|已).*?突破.*?{short_name}", text):
                    state.setdefault("realm_change", realm_name)
                    break

                # 3. Weak Match: "突破" + No Negatives
                if "突破" in text:
                    negatives = [
                        "尝试突破", "试图突破", "准备突破", "未能突破", "突破失败",
                        "差点", "可惜", "未曾", "难以突破", "企图突破", "想要突破",
                        "渴望突破", "梦想突破", "打算突破"
                    ]
                    if not any(neg in text for neg in negatives):
                        state.setdefault("realm_change", realm_name)
                        break
