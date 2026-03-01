<template>
  <div class="h-screen w-full relative flex flex-col overflow-hidden">
    
    <!-- === 全局背景装饰层 (Persisted) === -->
    <div class="start-bg">
        <div class="mountain mountain-1"></div>
        <div class="mountain mountain-2"></div>
        <div class="mountain mountain-3"></div>
        <div class="golden-halo"></div>
        <div class="particle p1"></div>
        <div class="particle p2"></div>
        <div class="particle p3"></div>
        <div class="particle p4"></div>
        <div class="particle p5"></div>
        <div class="particle p6"></div>
        <div class="particle p7"></div>
        <div class="particle p8"></div>
    </div>
    
    <!-- === 全局顶部功能区 (Settings & Menu) === -->
    <!-- 左上角布局，适配微信小程序胶囊按钮 (Capsule Style Unification) -->
    <div class="global-header-actions left-layout capsule-container" 
         :style="{ 
             top: (capsuleInfo.top || (statusBarHeight + 4)) + 'px', 
             height: (capsuleInfo.height || 32) + 'px',
             left: '12px',
             width: step === 3 ? '87px' : (capsuleInfo.height || 32) + 'px'
         }">
        
        <!-- 设置按钮 -->
        <div class="capsule-btn" @click="toggleSettings">
            <image :src="UI_ICONS.settings" class="icon-img" mode="aspectFit" />
        </div>
        
        <!-- 分割线 -->
        <div class="capsule-divider" v-if="step === 3"></div>
        
        <!-- 菜单按钮 -->
        <div class="capsule-btn" @click="toggleDrawer" v-if="step === 3">
            <image :src="UI_ICONS.menu" class="icon-img" mode="aspectFit" />
        </div>
    </div>
    
    <!-- === 境界突破横幅 === -->
    <transition name="realm-up">
      <div v-if="realmUpInfo" class="realm-up-banner" @click="realmUpInfo = null">
          <div class="realm-up-icon">⚡</div>
          <div class="realm-up-text">
              <div class="realm-up-title">境界突破！</div>
              <div class="realm-up-detail">{{ realmUpInfo.old }} → {{ realmUpInfo.new }}</div>
          </div>
      </div>
    </transition>
    
    <!-- === 步骤组件 === -->
    <StartScreen v-if="step === 0" @next="onStartName" />
    
    <TalentSelection v-if="step === 1" :totalNavHeight="totalNavHeight" @next="onTalentsConfirmed" />
    
    <StatAllocation v-if="step === 2" :totalNavHeight="totalNavHeight" @next="onStatsConfirmed" />

    <!-- === 游戏主界面 (HUD + Chat + Controls) === -->
    <template v-if="step === 3">
        <!-- HUD (Integrated Menu/Settings) -->
        <GameHUD 
            :statusBarHeight="statusBarHeight" 
            :navBarHeight="navBarHeight"
        />

        <!-- 聊天流 -->
        <GameChat />
        
        <!-- 抽屉 (状态面板) -->
        <StatusPanel :visible="isDrawerOpen" @close="isDrawerOpen = false" />
    </template>

    <!-- 设置模态框 (Global) -->
    <SettingsModal :visible="isSettingsOpen" @close="isSettingsOpen = false" />

  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue';
import { onShow, onHide } from '@dcloudio/uni-app';
import { API_BASE, WS_BASE } from '../../config';
import { UI_ICONS } from '@/utils/ui_icons';
import { useGameState, AUTO_SAVE_KEY } from '@/composables/useGameState';
import { useGameSocket } from '@/composables/useGameSocket';

// Components
import StartScreen from '@/components/StartScreen.vue';
import TalentSelection from '@/components/TalentSelection.vue';
import StatAllocation from '@/components/StatAllocation.vue';
import GameHUD from '@/components/GameHUD.vue';
import GameChat from '@/components/GameChat.vue';
import StatusPanel from '@/components/StatusPanel.vue';
import SettingsModal from '@/components/SettingsModal.vue';

// State
const { 
    gameState, logs, step, suggestions, isGameOver, realmUpInfo, 
    talentPool, selectedTalents, isDrawerOpen, isSettingsOpen,
    resetState, loadAutoSave, handleServerMessage, eventHooks
} = useGameState();

const gameSocket = useGameSocket();

const inputName = ref('');
const clientId = 'player_' + Math.random().toString(36).substr(2, 9);

// UI Dimensions
const statusBarHeight = ref(uni.getSystemInfoSync().statusBarHeight || 20);
const navBarHeight = ref(44); // Default, will update
const capsuleInfo = ref({ top: 0, height: 32 }); // Default for H5

const totalNavHeight = computed(() => statusBarHeight.value + navBarHeight.value);

// === Event Handlers ===

import { drawTalents } from '@/utils/talents';

// ... (keep imports)

// 0. Start Screen -> 1. Talent
const onStartName = async (name) => {
    gameState.profile.name = name;
    inputName.value = name;
    
    uni.showLoading({ title: '推衍天机...' });
    
    // Simulate async delay for effect
    setTimeout(() => {
        const talents = drawTalents(10);
        talentPool.value = talents;
        uni.hideLoading();
        step.value = 1;
    }, 600);
};

// 1. Talent -> 2. Stats
const onTalentsConfirmed = () => {
    gameState.profile.talents = selectedTalents.value.map(t => t.name);
    step.value = 2;
};

// 2. Stats -> 3. Game Start
const onStatsConfirmed = async () => {
    step.value = 3;
    
    // Initial Log
    logs.value.push({
        interaction_count: 0,
        content: `你名为 **${gameState.profile.name}**，出生于商朝末年...`,
        finished: true,
        isUser: false
    });
    
    await connectAndStart();
};

const setupAndConnectSocket = async (wsUrl) => {
    gameSocket.clearHandlers();
    
    // Register Message Handler
    gameSocket.onMessage(handleServerMessage);
    
    // Register Status Handler
    gameSocket.onStatusChange(({ status }) => {
        if (status === 'reconnecting') {
            uni.showToast({ title: '网络波动，感应天机中...', icon: 'none', duration: 3000 });
        } else if (status === 'connected') {
            uni.showToast({ title: '✅ 灵气重现，天道指引恢复', icon: 'none', duration: 2000 });
        }
    });

    await gameSocket.connect(wsUrl);
};

const connectAndStart = async () => {
    const wsUrl = `${WS_BASE}/ws/game/${clientId}`;
    try {
        await setupAndConnectSocket(wsUrl);
        
        // Send Start Action
        // Use manually constructed packet since we are in setup phase
        gameSocket.send({
            type: 'action',
            content: "开始我的一生",
            profile: gameState.profile,
            history: []
        });
        
    } catch (err) {
        console.error('WebSocket Connecting Failed:', err);
        uni.showModal({
            title: '连接失败',
            content: '无法连接到服务器，请检查后端是否启动。',
            showCancel: false
        });
        step.value = 2;
        logs.value.pop();
    }
};

onShow(() => {
    // 微信小程序切回前台时，补偿重连逻辑
    if (step.value === 3 && !gameSocket.isConnected.value) {
        console.log("App entered foreground, checking WebSocket connection...");
        const wsUrl = `${WS_BASE}/ws/game/${clientId}`;
        setupAndConnectSocket(wsUrl).catch(e => console.error("Foreground reconnect failed:", e));
    }
});

onHide(() => {
    console.log("App entered background.");
    // 放入后台，由系统底层维护，如果微信杀死 Socket，回到前台时 onShow 会补救
});

const toggleDrawer = () => isDrawerOpen.value = !isDrawerOpen.value;
const toggleSettings = () => isSettingsOpen.value = !isSettingsOpen.value;

// === Lifecycle & Auto Save ===

onMounted(() => {
    // Hooks
    eventHooks.onShowToast = (title) => uni.showToast({ title, icon: 'none', duration: 3000 });
    
    // Expose restore handler to children (SettingsModal) to avoid hard reloads
    eventHooks.onRestoreGame = async (saveData) => {
        uni.showToast({ title: '时空回溯中...', icon: 'none' });
        await restoreGame(saveData);
    };
    
    // Platform adaptation for Header Layout
    // #ifdef MP-WEIXIN
    const menuButton = uni.getMenuButtonBoundingClientRect();
    if (menuButton) {
        // Calculate Nav Bar Height based on Capsule
        const topMargin = menuButton.top - statusBarHeight.value;
        navBarHeight.value = (topMargin * 2) + menuButton.height;
        
        // Store capsule info for our left-side buttons
        capsuleInfo.value = {
            top: menuButton.top,
            height: menuButton.height,
            width: menuButton.width
        };
    }
    // #endif
    
    // #ifdef H5
    // H5 defaults (Standard Web Capsule)
    capsuleInfo.value = {
        top: statusBarHeight.value + 6,
        height: 32,
        width: 87 
    };
    // #endif

    // Check Auto Save
    const autoSaveRaw = uni.getStorageSync(AUTO_SAVE_KEY);
    if (autoSaveRaw) {
        try {
            const save = JSON.parse(autoSaveRaw);
            if (save && save.profile && save.profile.name) {
                uni.showModal({
                    title: '检测到存档',
                    content: `上次修行者: ${save.profile.name} | ${save.profile.realm} | 第${save.profile.interaction_count}劫\n是否继续？`,
                    confirmText: '继续修行',
                    cancelText: '重新开始',
                    success: (res) => {
                        if (res.confirm) {
                            restoreGame(save);
                        } else {
                            uni.removeStorageSync(AUTO_SAVE_KEY);
                        }
                    }
                });
            }
        } catch (e) {
            console.error('Auto save parse error', e);
        }
    }
});

const restoreGame = async (saveData) => {
    loadAutoSave(saveData);
    
    if (step.value === 3) {
        const wsUrl = `${WS_BASE}/ws/game/${clientId}`;
        await setupAndConnectSocket(wsUrl).catch(e => console.log('Restore connect error:', e));
    }
    
    // Scroll to bottom
    if (eventHooks.onScrollToBottom) eventHooks.onScrollToBottom();
};

</script>

<style>
/* Global Styles or Shared Styles */
.start-bg {
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    pointer-events: none;
    z-index: 0;
    background: #000;
}

/* Include mountain/particle CSS from original file if they are not in components */
/* Since they are static decorations, we can keep them here */
.mountain { position: absolute; bottom: 0; width: 100%; background-repeat: no-repeat; background-position: bottom center; background-size: cover; opacity: 0.6; transition: all 1s ease; }
.mountain-1 { height: 45%; background-image: url('https://raw.githubusercontent.com/yeyupiaoling/fengshen-assets/main/mountain_near.png'); z-index: 3; filter: brightness(0.6) sepia(0.2); }
.mountain-2 { height: 60%; background-image: url('https://raw.githubusercontent.com/yeyupiaoling/fengshen-assets/main/mountain_mid.png'); z-index: 2; opacity: 0.4; bottom: 10%; }
.mountain-3 { height: 80%; background-image: url('https://raw.githubusercontent.com/yeyupiaoling/fengshen-assets/main/mountain_far.png'); z-index: 1; opacity: 0.3; bottom: 20%; }
.golden-halo { position: absolute; top: -20%; left: 50%; transform: translateX(-50%); width: 150%; height: 80vh; background: radial-gradient(circle, rgba(212,175,55,0.15) 0%, rgba(0,0,0,0) 70%); z-index: 4; pointer-events: none; animation: halo-pulse 8s infinite ease-in-out; }
@keyframes halo-pulse { 0%, 100% { opacity: 0.5; transform: translateX(-50%) scale(1); } 50% { opacity: 0.8; transform: translateX(-50%) scale(1.1); } }

.particle { position: absolute; width: 4px; height: 4px; background: #d4af37; border-radius: 50%; box-shadow: 0 0 10px #d4af37; opacity: 0; animation: float-up 6s infinite linear; pointer-events: none; z-index: 5; }
.p1 { left: 10%; animation-delay: 0s; }
.p2 { left: 30%; animation-delay: 1.5s; width: 3px; height: 3px; }
.p3 { left: 50%; animation-delay: 3s; }
.p4 { left: 70%; animation-delay: 0.5s; width: 5px; height: 5px; }
.p5 { left: 90%; animation-delay: 2s; }
.p6 { left: 20%; animation-delay: 4s; width: 2px; height: 2px; }
.p7 { left: 60%; animation-delay: 1s; }
.p8 { left: 80%; animation-delay: 3.5s; }
@keyframes float-up { 0% { bottom: -10px; opacity: 0; } 20% { opacity: 0.8; } 100% { bottom: 100%; opacity: 0; } }

/* Realm Up Banner */
.realm-up-banner { position: fixed; top: 120px; left: 50%; transform: translateX(-50%); background: rgba(0,0,0,0.9); border: 2px solid #d4af37; padding: 16px 32px; border-radius: 8px; z-index: 200; display: flex; align-items: center; gap: 16px; box-shadow: 0 0 50px rgba(212,175,55,0.5); width: 80%; max-width: 400px; }
.realm-up-enter-active { animation: realm-slide-in 0.5s ease-out; }
.realm-up-leave-active { animation: realm-slide-out 0.3s ease-in; }
@keyframes realm-slide-in { from { transform: translate(-50%, -100%); opacity: 0; } to { transform: translate(-50%, 0); opacity: 1; } }
@keyframes realm-slide-out { from { transform: translate(-50%, 0); opacity: 1; } to { transform: translate(-50%, -100%); opacity: 0; } }
.realm-up-icon { font-size: 32px; animation: pulse 1s infinite; }
.realm-up-text { flex: 1; }
.realm-up-title { color: #d4af37; font-size: 18px; font-weight: bold; margin-bottom: 4px; font-family: 'Noto Serif SC', serif; letter-spacing: 2px; }
.realm-up-detail { color: #fff; font-size: 14px; opacity: 0.9; }

/* Global Header Actions (Capsule Style) */
.global-header-actions {
    position: fixed;
    z-index: 100; /* Ensure it is above GameHUD (z-index 50) */
    display: flex;
    align-items: center;
}

.capsule-container {
    background: rgba(0, 0, 0, 0.25);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 100px; /* Pill shape */
    display: flex;
    align-items: center;
    justify-content: space-evenly;
    /* width is dynamic based on content */
    box-sizing: border-box;
    transition: width 0.3s ease;
}

.capsule-btn {
    flex: 1;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    border-radius: 0; /* Container has radius */
}
.capsule-btn:active { background: rgba(255, 255, 255, 0.1); }

.capsule-divider {
    width: 1px;
    height: 18px;
    background: rgba(255, 255, 255, 0.15);
}

.icon-img { width: 20px; height: 20px; opacity: 0.9; }

</style>
