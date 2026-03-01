<template>
    <div class="hud-container" :style="{ paddingTop: statusBarHeight + 'px' }">
        <!-- 墨玉胶囊容器 -->
        <div class="jade-capsule">
            
            <!-- 境界珠 (Realm Orb) -->
            <div class="realm-orb" :class="getRealmClass(gameState.profile.realm)">
                {{ (gameState.profile.realm || '凡')[0] }}
            </div>

            <!-- 信息区 -->
            <div class="info-group font-serif">
                <span class="name-text">{{ gameState.profile.name || '无名氏' }}</span>
                <span class="divider"></span>
                <span class="time-text">{{ gameState.profile.current_time_display || '帝辛1年' }}</span>
            </div>

            <!-- 底部内嵌 HP 条 (已移除) -->
        </div>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useGameState } from '@/composables/useGameState';

const props = defineProps({
    statusBarHeight: { type: Number, default: 20 },
    navBarHeight: { type: Number, default: 44 }
});

const { gameState } = useGameState();

// hpPercent logic removed

// 简单的境界颜色映射
const getRealmClass = (realm) => {
    if (!realm || typeof realm !== 'string') return 'realm-fan';
    if (realm.includes('炼气')) return 'realm-lian';
    if (realm.includes('筑基')) return 'realm-zhu';
    if (realm.includes('金丹')) return 'realm-jin';
    if (realm.includes('元婴')) return 'realm-yuan';
    if (realm.includes('化神')) return 'realm-hua';
    if (realm.includes('渡劫')) return 'realm-du';
    if (realm.includes('大乘')) return 'realm-da';
    return 'realm-fan';
};
</script>

<style scoped>
.hud-container {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 50;
    display: flex;
    justify-content: center;
    pointer-events: none; /* 让出点击事件给胶囊 */
    padding-bottom: 10px;
}

/* 墨玉胶囊主体 */
.jade-capsule {
    pointer-events: auto;
    display: flex;
    align-items: center;
    /* 深青色磨砂玉石底色 */
    background: linear-gradient(180deg, rgba(30, 45, 35, 0.95), rgba(15, 20, 18, 0.98));
    /* 淡金边框 */
    border: 1px solid rgba(212, 175, 55, 0.3);
    /* 投影 + 顶部高光 */
    box-shadow: 
        0 4px 12px rgba(0,0,0,0.3),
        inset 0 1px 1px rgba(255,255,255,0.15);
    border-radius: 999px;
    padding: 6px 16px 8px 6px; /* 底部稍微多留一点给 HP 条 */
    backdrop-filter: blur(8px);
    position: relative;
    margin-top: 4px; /* 稍微下移一点 */
    min-width: 180px;
    max-width: 280px;
    overflow: hidden;
}

/* 境界珠 */
.realm-orb {
    width: 28px; height: 28px;
    border-radius: 50%;
    /* 默认凡人：青灰 */
    background: radial-gradient(circle at 30% 30%, #a7f3d0, #059669);
    color: #064e3b;
    font-size: 14px;
    font-weight: bold;
    display: flex; align-items: center; justify-content: center;
    margin-right: 10px;
    box-shadow: 0 0 8px rgba(16, 185, 129, 0.4);
    font-family: 'Noto Serif SC', serif;
    border: 1px solid rgba(255,255,255,0.2);
    flex-shrink: 0;
}

/* 境界变色逻辑 */
.realm-lian { background: radial-gradient(circle at 30% 30%, #bae6fd, #0284c7); color: #0c4a6e; box-shadow: 0 0 8px rgba(14, 165, 233, 0.4); }
.realm-zhu  { background: radial-gradient(circle at 30% 30%, #fde047, #ca8a04); color: #422006; box-shadow: 0 0 8px rgba(234, 179, 8, 0.4); }
.realm-jin  { background: radial-gradient(circle at 30% 30%, #fcd34d, #b45309); color: #451a03; box-shadow: 0 0 10px rgba(245, 158, 11, 0.5); }
.realm-yuan { background: radial-gradient(circle at 30% 30%, #e9d5ff, #9333ea); color: #3b0764; box-shadow: 0 0 12px rgba(147, 51, 234, 0.5); }
.realm-du   { background: radial-gradient(circle at 30% 30%, #fecaca, #dc2626); color: #450a0a; box-shadow: 0 0 14px rgba(220, 38, 38, 0.6); }
.realm-da   { background: radial-gradient(circle at 30% 30%, #e7e5e4, #000000); color: #ffffff; border: 1px solid gold; box-shadow: 0 0 16px rgba(255, 215, 0, 0.5); }

/* 信息区 */
.info-group {
    display: flex;
    align-items: center;
    color: #e5e5e5;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.name-text { font-weight: bold; font-size: 15px; color: var(--text-highlight); }
.divider { 
    width: 1px; height: 12px; 
    background: rgba(255,255,255,0.2); 
    margin: 0 8px; 
}
.time-text { font-size: 13px; color: var(--text-dim); }

/* 底部内嵌 HP 条 */
.capsule-hp-track {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: rgba(0, 0, 0, 0.3);
}

.capsule-hp-fill {
    height: 100%;
    /* 红色警示色 → 绿色健康色 ? 暂时统一用高亮色 */
    background: linear-gradient(90deg, #ca8a04, #facc15);
    width: 50%;
    transition: width 0.3s ease-out;
    box-shadow: 0 0 4px rgba(250, 204, 21, 0.4);
}
</style>
