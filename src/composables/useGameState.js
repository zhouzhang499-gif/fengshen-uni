import { toRefs, computed } from 'vue';
import { useGameData } from './useGameData';
import { useGameUI } from './useGameUI';
import { processStateUpdate } from './useStateProcessor';
import { STAT_META, AUTO_SAVE_KEY } from '@/utils/constants';

/**
 * Global Game State Facade
 * 聚合 useGameData 和 useGameUI，保持 API 兼容性
 */

export { AUTO_SAVE_KEY };

export function useGameState() {
    const { gameData, isGameOver, resetData, updateProfile } = useGameData();
    const { uiState, eventHooks, resetUI, addLog, setSuggestions } = useGameUI();

    // 1. Reset Logic (聚合)
    const resetState = () => {
        resetData();
        resetUI();
    };

    // 2. Auto Save Logic (仅保存 Data + Logs + Step)
    const autoSave = () => {
        if (uiState.step !== 3) return;

        // [FE-2 Fix] 深拷贝前，将 Set 类型字段转为 Array，防止 JSON.stringify 丢失数据
        const profileSnapshot = JSON.parse(JSON.stringify(gameData.profile, (key, value) => {
            if (value instanceof Set) return [...value];
            return value;
        }));

        const data = {
            profile: profileSnapshot,
            logs: uiState.logs.slice(-50), // 保留最近50条
            step: uiState.step,
            suggestions: uiState.suggestions,
            timestamp: Date.now(),
            isAuto: true
        };
        uni.setStorageSync(AUTO_SAVE_KEY, JSON.stringify(data));
    };

    const loadAutoSave = (saveData) => {
        if (saveData.profile) Object.assign(gameData.profile, saveData.profile);
        if (saveData.logs) uiState.logs = saveData.logs;
        if (saveData.step !== undefined) uiState.step = saveData.step;
        if (saveData.suggestions) uiState.suggestions = saveData.suggestions;
        // isGameOver is computed, usually auto-updates based on profile content
    };

    let tokenBuffer = '';
    let tokenBufferTimer = null;

    const flushTokenBuffer = () => {
        const currentLog = uiState.logs.length > 0 ? uiState.logs[uiState.logs.length - 1] : null;
        if (!currentLog || currentLog._jsonHit || !tokenBuffer) {
            tokenBuffer = '';
            return;
        }

        currentLog.content += tokenBuffer;
        tokenBuffer = '';

        const separatorRegex = /(-+\s*JSON\s*START\s*-+)|(<data)/i;
        const match = currentLog.content.match(separatorRegex);

        if (match) {
            currentLog.content = currentLog.content.substring(0, match.index);
            currentLog._jsonHit = true;
        }

        if (eventHooks.onScrollToBottom) eventHooks.onScrollToBottom();
    };

    // 3. Message Handling Logic (迁移至此处或保持在这里调用 updateProfile)
    const handleServerMessage = (data) => {
        if (!data) return;

        // Session Restoration
        if (data.type === 'init_state') {
            if (data.profile) {
                console.log(">>> Restoring Session State");
                Object.assign(gameData.profile, data.profile);
                if (data.profile.stats) {
                    gameData.profile.effectiveStats = data.profile.stats;
                }

                uiState.step = 2;
                setTimeout(() => { uiState.step = 3; }, 100);

                addLog({
                    interaction_count: '-',
                    content: '>>> [天道] 此时空连接已恢复。',
                    finished: true,
                    isUser: false
                });
            }
            if (data.talent_map) {
                gameData.talentMap = data.talent_map;
            }
            return;
        }

        // [BUG-2 Fix] Safety check for logs
        const currentLog = uiState.logs.length > 0 ? uiState.logs[uiState.logs.length - 1] : null;

        // Error Handling [BUG-3 Fix]
        if (data.type === 'error') {
            if (eventHooks.onShowToast) eventHooks.onShowToast(data.message || '系统异常');
            uiState.isTyping = false;
            uiState.isAnalyzing = false;
            return;
        }

        // Token Streaming
        if (data.type === 'token') {
            tokenBuffer += data.content;
            if (!tokenBufferTimer) {
                tokenBufferTimer = setTimeout(() => {
                    flushTokenBuffer();
                    tokenBufferTimer = null;
                }, 50); // 50ms batching window
            }
            return;
        }
        // Analyzing
        else if (data.type === 'analyzing') {
            uiState.isAnalyzing = true;
            if (eventHooks.onScrollToBottom) eventHooks.onScrollToBottom();
        }
        // Update
        else if (data.type === 'update') {
            if (data.state_update) {
                processStateUpdate(data.state_update, gameData, { addLog, setSuggestions, autoSave }, eventHooks);
            }
            if (data.suggestions) setSuggestions(data.suggestions);
        }
        // Complete
        else if (data.type === 'complete') {
            // Ensure any buffered tokens are printed before finalizing
            if (tokenBufferTimer) {
                clearTimeout(tokenBufferTimer);
                tokenBufferTimer = null;
            }
            flushTokenBuffer();

            if (currentLog) {
                currentLog.finished = true;

                // Final cleanup
                const separatorRegex = /-+\s*JSON\s*START\s*-+/i;
                const match = currentLog.content.match(separatorRegex);
                if (match) {
                    currentLog.content = currentLog.content.substring(0, match.index);
                }
            }

            uiState.isTyping = false;
            uiState.isAnalyzing = false;

            // [WeChat MP Performance] 长列表截断：防止 DOM 节点过多导致小程序卡死
            const MAX_LOGS = 50;
            if (uiState.logs.length > MAX_LOGS) {
                // Keep the most recent 50 logs. If we remove from the beginning, Vue will re-render list efficiently.
                uiState.logs.splice(0, uiState.logs.length - MAX_LOGS);
            }
        }
        // Rollback
        else if (data.type === 'rollback_success') {
            if (data.profile) Object.assign(gameData.profile, data.profile);
            if (uiState.logs.length >= 2) {
                uiState.logs.splice(uiState.logs.length - 2, 2);
            }
            if (eventHooks.onShowToast) eventHooks.onShowToast('时光倒流...');
            setSuggestions([]);
            uiState.isAnalyzing = false;
        }
    };



    // Expose EVERYTHING to mimic old useGameState
    // Use toRefs for reactivity destructuring in components
    return {
        // Data
        gameState: gameData, // Mapping gameData to old 'gameState' name
        profile: gameData.profile,
        talentPool: toRefs(gameData).talentPool,
        selectedTalents: toRefs(gameData).selectedTalents,
        realmUpInfo: toRefs(gameData).realmUpInfo,
        isGameOver,

        // UI
        logs: toRefs(uiState).logs,
        step: toRefs(uiState).step,
        suggestions: toRefs(uiState).suggestions,
        isTyping: toRefs(uiState).isTyping,
        isAnalyzing: toRefs(uiState).isAnalyzing,
        isDrawerOpen: toRefs(uiState).isDrawerOpen,
        isSettingsOpen: toRefs(uiState).isSettingsOpen,

        // Methods
        resetState,
        autoSave,
        loadAutoSave,
        handleServerMessage,
        eventHooks
    };
}
