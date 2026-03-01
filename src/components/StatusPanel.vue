<template>
    <div class="drawer" :class="{ open: visible }">
        <div class="drawer-handle"></div>
        <div class="drawer-header">
            <span class="font-serif text-lg">修仙法牍</span>
            <span @click="onClose" class="close-btn">
                <image :src="UI_ICONS.close" class="icon-md" mode="aspectFit" />
            </span>
        </div>
        <div class="drawer-body">

            <!-- 命格 (Header) -->
            <div class="panel-header">
                <div class="panel-realm">
                    <span>{{ gameState.profile.realm || '凡人' }}</span>
                </div>
                <div class="panel-name font-serif">
                    {{ gameState.profile.name || '无名氏' }}
                    <span class="text-xs text-[var(--text-dim)] ml-2" style="font-family: sans-serif; font-weight: normal;">
                        {{ Math.floor(gameState.profile.age || 16) }}岁 / 寿{{ gameState.profile.lifespan || 100 }}
                    </span>
                </div>
                <div class="panel-meta">
                    <!-- HP/Karma Removed -->
                </div>
            </div>

            <!-- 根骨 (Attributes) -->
            <div class="panel-section-title">根骨</div>
            <div class="attr-grid">
                <div class="attr-card" v-for="stat in ['physique', 'wisdom', 'luck', 'charisma']" :key="stat">
                    <div class="attr-icon-wrap" :style="{ background: STAT_META[stat].color.replace('linear-gradient', 'rgba').replace('90deg, ', '').split(',')[0] + '1A)' }">
                         <image :src="UI_ICONS[stat]" class="attr-icon-svg" mode="aspectFit" />
                    </div>
                    <div class="attr-label">{{ STAT_META[stat].label }}</div>
                    <div class="attr-value">{{ gameState.profile.stats?.[stat] || 0 }}</div>
                    <div class="attr-bar">
                        <div class="attr-bar-fill" :style="{ width: Math.min((gameState.profile.stats?.[stat] || 0) / 20 * 100, 100) + '%', background: STAT_META[stat].color }"></div>
                    </div>
                </div>
            </div>

            <!-- 天地编年史 -->
            <div class="panel-section-title">天地编年史</div>
            <div class="world-line-box">
                <div class="world-log-list">
                    <div v-if="!gameState.profile.world_log || gameState.profile.world_log.length === 0" class="text-xs text-[var(--text-dim)] text-center py-2">
                        天道稳固，尚无变动
                    </div>
                    <div v-else v-for="(log, idx) in (gameState.profile.world_log || []).slice().reverse().slice(0, 3)" :key="idx" class="world-log-item">
                        <div class="w-full flex justify-between items-center mb-1">
                            <span class="text-[10px] opacity-60">{{ log.time }}</span>
                        </div>
                        <div class="text-xs">{{ log.event }}</div>
                    </div>
                </div>
            </div>

            <!-- 天赋 -->
            <div class="panel-section-title">天赋</div>
            <div class="talent-list">
                <div v-for="t in gameState.profile.talents" :key="t" class="talent-card cursor-pointer" @click="showTalentDetail(t)">
                    <span>{{ t }}</span>
                </div>
                <div v-if="!gameState.profile.talents || gameState.profile.talents.length === 0" class="text-center text-[var(--text-dim)] text-sm py-2">未觉醒</div>
            </div>

            <!-- 背包 -->
            <div class="panel-section-title">背包</div>
            <div class="inventory-grid">
                <div v-if="!gameState.profile.inventory || gameState.profile.inventory.length === 0" class="inventory-empty">空空如也</div>
                <div v-for="(item, idx) in gameState.profile.inventory" :key="idx" class="inventory-item">
                    <div class="inventory-item-info">
                        <div class="inventory-item-name">
                            <span :class="'text-' + (item.rarity || 'n').toLowerCase()">{{ item.name }}</span>
                            <span class="inventory-item-type">{{ item.type }}</span> 
                            <span v-if="item.quantity > 1" class="inventory-item-qty">x{{ item.quantity }}</span>
                        </div>
                        <div class="inventory-item-desc">{{ item.desc }}</div>
                    </div>
                    <button v-if="['法宝','武器','神兵','仙器','灵宝','防具','饰品','道具'].includes(item.type)" class="action-btn-sm" @click="onEquip(item.name)">装备</button>
                </div>
            </div>

            <div class="h-12"></div>
        </div>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useGameState } from '@/composables/useGameState';
import { useGameSocket } from '@/composables/useGameSocket';
import { UI_ICONS } from '@/utils/ui_icons';
import { STAT_META } from '@/utils/constants';

const props = defineProps(['visible']);
const emit = defineEmits(['close']);
const { gameState } = useGameState();
const gameSocket = useGameSocket();

const onClose = () => emit('close');

const showTalentDetail = (talentName) => {
    const desc = gameState.talentMap ? gameState.talentMap[talentName] : "天机不可泄露";
    uni.showModal({
        title: talentName,
        content: desc,
        showCancel: false,
        confirmText: "悟了"
    });
};

const onEquip = (name) => {
    gameSocket.send({
        type: 'cmd',
        content: 'equip',
        payload: name,
        profile: gameState.profile
    });
};
</script>

<style scoped>
/* Copy StatusPanel related CSS from index.vue */
.drawer {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: rgba(18, 18, 18, 0.95);
    border-top: 1px solid rgba(212, 175, 55, 0.15);
    border-radius: 20px 20px 0 0;
    height: 75vh;
    z-index: 90;
    transform: translateY(110%);
    transition: transform 0.3s cubic-bezier(0.2, 0.8, 0.2, 1);
    max-width: 640px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    box-shadow: 0 -5px 30px rgba(0, 0, 0, 0.6);
    backdrop-filter: blur(12px);
}

.drawer.open {
    transform: translateY(0);
}

.drawer-header {
    padding: 20px 24px;
    border-bottom: 1px solid rgba(212, 175, 55, 0.12);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: bold;
    color: var(--text-highlight);
    font-size: 18px;
}

.close-btn {
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 50%;
    cursor: pointer;
}

.drawer-body {
    padding: 24px;
    overflow-y: auto;
    flex: 1;
}

.panel-header {
    background: rgba(255, 255, 255, 0.03);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 24px;
    border: 1px solid rgba(255, 255, 255, 0.05);
}

.panel-name {
    font-size: 20px;
    color: var(--text-main);
    font-weight: bold;
    margin-bottom: 8px;
}

.panel-meta {
    display: flex;
    gap: 16px;
    font-size: 13px;
    color: var(--text-dim);
}

.panel-meta-item {
    display: flex;
    align-items: center;
}

.panel-section-title {
    font-size: 14px;
    color: var(--text-highlight);
    font-weight: bold;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 24px;
}
.panel-section-title:first-of-type { margin-top: 0; }

.attr-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
}

.attr-card {
    background: rgba(30, 30, 30, 0.5);
    border-radius: 8px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    border: 1px solid rgba(255, 255, 255, 0.03);
}

.attr-icon-wrap {
    width: 36px; height: 36px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    margin-bottom: 10px;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

.attr-icon-svg { width: 22px; height: 22px; }
.attr-label { font-size: 12px; color: var(--text-dim); margin-bottom: 4px; }
.attr-value { font-size: 20px; font-weight: bold; color: var(--text-main); font-family: 'Noto Serif SC', serif; margin-bottom: 8px; }

.attr-bar { width: 100%; height: 4px; background: rgba(255, 255, 255, 0.1); border-radius: 2px; overflow: hidden; }
.attr-bar-fill { height: 100%; }

.inventory-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(255, 255, 255, 0.03);
    padding: 12px;
    border-radius: 8px;
    margin-bottom: 8px;
    min-height: 64px;
}

.inventory-item-name { font-size: 14px; color: var(--text-main); font-weight: bold; margin-bottom: 2px; }
.inventory-item-desc { font-size: 12px; color: var(--text-dim); }
.inventory-item-type { font-size: 10px; background: rgba(255, 255, 255, 0.1); padding: 1px 4px; border-radius: 3px; margin-left: 6px; font-weight: normal; color: #ccc; }

.action-btn-sm { font-size: 12px; padding: 6px 12px; border-radius: 4px; border: 1px solid var(--border); background: #252525; color: #ccc; cursor: pointer; }
.action-btn-sm:hover { border-color: var(--text-highlight); color: var(--text-highlight); }

/* Keep world line styles same for now */
.world-line-box {
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(239, 68, 68, 0.2);
    border-radius: 8px;
    padding: 12px;
}

.world-log-item {
    background: rgba(255, 255, 255, 0.02);
    padding: 6px 8px;
    border-radius: 4px;
    margin-bottom: 4px;
    border-left: 2px solid rgba(239, 68, 68, 0.4);
}

.talent-list { display: flex; flex-wrap: wrap; gap: 8px; }
.talent-card { 
    background: rgba(212, 175, 55, 0.1); 
    border: 1px solid rgba(212, 175, 55, 0.3); 
    padding: 8px 16px; 
    border-radius: 20px; 
    font-size: 13px; 
    color: var(--text-highlight); 
}
</style>
