import { reactive, ref } from 'vue';

// UI 交互状态 (会话级，无需持久化或单独持久化)
const uiState = reactive({
    step: 0, // 0:Start, 1:Talent, 2:Stats, 3:Game
    logs: [],
    suggestions: [],
    isTyping: false,
    isAnalyzing: false, // Loading state
    isDrawerOpen: false,
    isSettingsOpen: false,
});

// 事件钩子 (解耦纯逻辑与 UI 副作用)
const eventHooks = reactive({
    onScrollToBottom: null,
    onShowToast: null
});

export function useGameUI() {

    const resetUI = () => {
        uiState.step = 0;
        uiState.logs = [];
        uiState.suggestions = [];
        uiState.isTyping = false;
        uiState.isAnalyzing = false;
        uiState.isDrawerOpen = false;
        uiState.isSettingsOpen = false;
    };

    const addLog = (logItem) => {
        uiState.logs.push(logItem);
        if (eventHooks.onScrollToBottom) {
            // Include a small delay to ensure DOM update
            setTimeout(eventHooks.onScrollToBottom, 50);
        }
    };

    const setSuggestions = (items) => {
        uiState.suggestions = items;
    };

    const toggleDrawer = () => uiState.isDrawerOpen = !uiState.isDrawerOpen;
    const toggleSettings = () => uiState.isSettingsOpen = !uiState.isSettingsOpen;

    return {
        uiState,
        eventHooks,
        resetUI,
        addLog,
        setSuggestions,
        toggleDrawer,
        toggleSettings
    };
}
