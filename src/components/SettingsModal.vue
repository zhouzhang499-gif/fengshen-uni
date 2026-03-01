<template>
    <div class="settings-modal" v-if="visible">
        <div class="settings-header">
            <span>
                <image :src="UI_ICONS.settings" class="icon-sm inline mr-2" mode="aspectFit" />
                系统设置
            </span>
            <span @click="onClose" class="cursor-pointer">
                <image :src="UI_ICONS.close" class="icon-md" mode="aspectFit" />
            </span>
        </div>
        <div class="settings-body">
            <!-- 存档位 -->
            <div class="settings-section-title">存档位</div>
            <div v-for="slotIdx in 3" :key="slotIdx" class="save-slot">
                <div class="save-slot-info">
                    <div class="save-slot-title">存档 {{ slotIdx }}</div>
                    <div class="save-slot-desc" v-if="saveSlots[slotIdx - 1]">
                        {{ saveSlots[slotIdx - 1].profile.name }} | {{ saveSlots[slotIdx - 1].profile.realm }} | 第{{ saveSlots[slotIdx - 1].profile.interaction_count }}劫
                    </div>
                    <div class="save-slot-desc" v-else>空</div>
                </div>
                <div class="save-slot-actions">
                    <button @click="saveGame(slotIdx - 1)" class="save-slot-btn save" :disabled="step < 3">保存</button>
                    <button @click="loadGame(slotIdx - 1)" class="save-slot-btn load" :disabled="!saveSlots[slotIdx - 1]">读取</button>
                </div>
            </div>

            <!-- 分隔线 -->
            <div class="settings-divider"></div>

            <!-- 重开 (仅在游戏进行时显示) -->
            <template v-if="step >= 3">
                <button @click="resetGame" class="settings-action-btn reset">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16" style="display:inline-block; vertical-align: -3px; margin-right: 4px;"><path d="M1 4v6h6"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>
                    重入轮回
                </button>
                <div class="text-xs text-[var(--text-dim)] text-center mt-2">放弃当前进度，重新开始</div>
            </template>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useGameState } from '@/composables/useGameState';
import { useGameSocket } from '@/composables/useGameSocket';
import { UI_ICONS } from '@/utils/ui_icons';
import { SAVE_KEY_PREFIX, AUTO_SAVE_KEY } from '@/utils/constants';

const props = defineProps(['visible']);
const emit = defineEmits(['close']);
const { gameState, logs, step, suggestions, resetState, loadAutoSave } = useGameState();
const gameSocket = useGameSocket();

const saveSlots = ref([null, null, null]);

const onClose = () => emit('close');

const refreshSaveSlots = () => {
    for (let i = 0; i < 3; i++) {
        const raw = uni.getStorageSync(SAVE_KEY_PREFIX + i);
        saveSlots.value[i] = raw ? JSON.parse(raw) : null;
    }
};

onMounted(() => {
    refreshSaveSlots();
});

// 保存游戏
const saveGame = (slotIndex) => {
    const data = {
        profile: JSON.parse(JSON.stringify(gameState.profile)),
        logs: logs.value.slice(-50),
        step: step.value,
        suggestions: suggestions.value,
        timestamp: Date.now()
    };
    uni.setStorageSync(SAVE_KEY_PREFIX + slotIndex, JSON.stringify(data));
    refreshSaveSlots();
    uni.showToast({ title: `存档 ${slotIndex + 1} 保存成功`, icon: 'success' });
};

// 读取游戏
const loadGame = (slotIndex) => {
    const raw = uni.getStorageSync(SAVE_KEY_PREFIX + slotIndex);
    if (!raw) return;
    
    const saveData = JSON.parse(raw);
    
    // Close current connection
    gameSocket.close();
    
    // Load state
    loadAutoSave(saveData);
    
    // Trigger reconnection via index.vue hook if in game
    if (saveData.step === 3) {
        if (eventHooks.onRestoreGame) {
            eventHooks.onRestoreGame(saveData);
            emit('close');
        } else {
            console.error("onRestoreGame hook not defined in index.vue");
            // Fallback
            uni.setStorageSync(AUTO_SAVE_KEY, raw);
            // #ifdef H5
            window.location.reload();
            // #endif
            // #ifndef H5
            uni.reLaunch({ url: '/pages/index/index' });
            // #endif
        }
    } else {
        uni.showToast({ title: `存档 ${slotIndex + 1} 读取成功`, icon: 'success' });
        emit('close');
    }
};

const resetGame = () => {
    uni.showModal({
        title: '退出游戏',
        content: '确定要结束今生，重入轮回吗？\n(未保存的进度将丢失)',
        confirmColor: '#ef4444',
        success: (res) => {
            if (res.confirm) {
                gameSocket.close();
                uni.removeStorageSync(AUTO_SAVE_KEY);
                resetState();
                emit('close');
            }
        }
    });
};
</script>

<style scoped>
/* Copy CSS from index.vue */
.settings-modal {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 85%;
    max-width: 400px;
    background: #1a1a1a;
    border: 1px solid rgba(212, 175, 55, 0.3);
    border-radius: 12px;
    z-index: 110;
    box-shadow: 0 10px 40px rgba(0,0,0,0.8);
    display: flex;
    flex-direction: column;
}

.settings-header {
    padding: 15px 20px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: var(--text-highlight);
    font-weight: bold;
}

.settings-body {
    padding: 20px;
}

.settings-section-title {
    font-size: 14px;
    color: var(--text-dim);
    margin-bottom: 10px;
}

.save-slot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(255, 255, 255, 0.05);
    padding: 10px 12px;
    border-radius: 6px;
    margin-bottom: 10px;
}

.save-slot-title { font-size: 14px; color: #fff; font-weight: bold; }
.save-slot-desc { font-size: 12px; color: var(--text-dim); margin-top: 2px; }

.save-slot-actions { display: flex; gap: 8px; }

.save-slot-btn {
    font-size: 12px;
    padding: 4px 10px;
    border-radius: 4px;
    border: 1px solid var(--border);
    background: #252525;
    color: #ccc;
    cursor: pointer;
}
.save-slot-btn.save:hover { border-color: var(--text-highlight); color: var(--text-highlight); }
.save-slot-btn.load:hover { border-color: #4a9eff; color: #4a9eff; }
.save-slot-btn:disabled { opacity: 0.3; cursor: not-allowed; }

.settings-divider { height: 1px; background: rgba(255, 255, 255, 0.1); margin: 20px 0; }

.settings-action-btn.reset {
    width: 100%;
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.4);
    color: #ef4444;
    padding: 10px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 14px;
}
.settings-action-btn.reset:hover { background: rgba(239, 68, 68, 0.25); }

.icon-sm { width: 16px; height: 16px; }
.icon-md { width: 24px; height: 24px; }
</style>
