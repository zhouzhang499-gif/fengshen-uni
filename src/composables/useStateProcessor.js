import { STAT_META } from '@/utils/constants';

/**
 * StateProcessor — 游戏状态更新处理器
 * 从 useGameState.js 中提取，专注于 state_update 的解析与分发
 * useGameState 负责聚合；StateProcessor 负责变更应用
 */

// 增量维护的字段：不应被后端全量覆盖
const INCREMENTAL_KEYS = ['inventory', 'equipped', 'world_log'];

/**
 * 处理后端下发的 state_update 对象
 * @param {Object} u - state_update 对象
 * @param {Object} gameData - 游戏数据 reactive 对象
 * @param {Object} uiActions - UI 操作回调 { addLog, setSuggestions, autoSave }
 * @param {Object} eventHooks - 事件钩子 { onScrollToBottom, onShowToast }
 */
export function processStateUpdate(u, gameData, uiActions, eventHooks) {
    const { addLog, setSuggestions, autoSave } = uiActions;
    const profile = gameData.profile;

    // 1. 基础字段同步
    Object.keys(u).forEach(key => {
        if (key === 'suggestions') {
            setSuggestions(u[key]);
        } else if (key === 'game_over' && u.game_over) {
            addLog({
                interaction_count: '-',
                content: '**【天道轮回】你的此世修行已终...是否重开？**',
                finished: true,
                isUser: false
            });
            setSuggestions(['重新开始']);
        } else if (key === 'current_mood') {
            profile.current_mood = u[key];
        } else if (key === 'memory') {
            profile.memory = u[key];
        } else if (key === 'npc_states') {
            profile.npc_states = u[key];
        } else if (key === 'effective_stats') {
            // [BUG-5 Fix] effective_stats goes to special field, NOT overwriting base stats
            profile.effectiveStats = u[key];
        } else if (key in profile && !INCREMENTAL_KEYS.includes(key)) {
            // [BUG-5 Fix] Allow 'stats' to update profile.stats normally
            profile[key] = u[key];
        }
    });

    // 2. 自动存档（每10回合）
    if (profile.interaction_count % 10 === 0) {
        autoSave();
    }

    // 3. 境界突破横幅
    if (u.realm_up) {
        gameData.realmUpInfo = u.realm_up;
        setTimeout(() => { gameData.realmUpInfo = null; }, 3000);
    }

    // 4. 增量更新：World Log
    if (u.world_log_add && Array.isArray(u.world_log_add)) {
        profile.world_log.push(...u.world_log_add);
    }

    // 5. 增量更新：新物品
    if (u.new_items && Array.isArray(u.new_items)) {
        u.new_items.forEach(newItem => {
            const existing = profile.inventory.find(i => i.name === newItem.name);
            if (existing) {
                existing.quantity += (newItem.quantity || 1);
            } else {
                profile.inventory.push(newItem);
            }
        });
        // Toast 提示
        if (eventHooks.onShowToast) {
            const itemNames = u.new_items.map(i => `${i.name} x${i.quantity || 1}`).join(', ');
            eventHooks.onShowToast(`获得物品: ${itemNames}`);
        }
    }

    // 6. 时间流逝提示
    if (u.time_passed && u.time_passed >= 0.1 && eventHooks.onShowToast) {
        const years = Math.floor(u.time_passed / 12);
        const months = (u.time_passed % 12).toFixed(1);
        let msg = `岁月如梭，转眼过了 ${months} 个月`;
        if (years > 0) msg = `光阴似箭，闭关 ${years} 年有余`;
        eventHooks.onShowToast(msg);
    }

    // 7. 属性变化提示
    if (u.stat_up && eventHooks.onShowToast) {
        const parts = u.stat_up.map(s => {
            const label = STAT_META[s.stat]?.label || s.stat;
            const arrow = s.delta > 0 ? '⬆️' : '⬇️';
            return `${label} ${arrow}${Math.abs(s.delta)}`;
        });
        eventHooks.onShowToast(parts.join(' | '));
    }

    // 8. 装备/背包全量同步
    if (u.equipped_sync) {
        profile.equipped = u.equipped_sync;
    }
    if (u.inventory_sync) {
        profile.inventory = u.inventory_sync;
    }
}
