<template>
    <div class="step-scene" :style="{ paddingTop: (totalNavHeight + 60) + 'px' }">
        <div class="msg assistant animate-ink-in" style="animation-delay: 0.1s;">
            <div class="msg-role">鸿钧</div>
            <div class="msg-text">
               汝尚有先天灵韵，当如何分配？
            </div>
        </div>

        <!-- 剩余点数显示 -->
        <div class="stat-remaining animate-ink-in" style="animation-delay: 0.2s;">
            <span class="stat-remaining-label">先天灵韵</span>
            <span class="stat-remaining-value">{{ remainingPoints }}</span>
        </div>

        <div class="stat-list animate-ink-in" style="animation-delay: 0.3s;">
            <div v-for="stat in statConfig" :key="stat.key" class="stat-row">
                <div class="stat-info">
                    <div class="stat-icon-wrapper w-8 h-8 mr-3 rounded-lg flex items-center justify-center bg-white/5 border border-white/10">
                        <image :src="UI_ICONS[stat.key]" class="icon-md" mode="aspectFit" />
                    </div>
                    <div>
                        <div class="stat-name">
                            {{ stat.label }} 
                            <!-- Bonus Indicator -->
                            <span v-if="talentBonus[stat.key] > 0" class="stat-bonus-text">
                                (+{{ talentBonus[stat.key] }}天命)
                            </span>
                            <span v-if="talentBonus[stat.key] < 0" class="stat-malus-text">
                                ({{ talentBonus[stat.key] }}天命)
                            </span>
                        </div>
                        <div class="stat-desc">{{ stat.desc }}</div>
                    </div>
                </div>
                <div class="stat-controls">
                    <button @click="modStat(stat.key, -1)" class="stat-btn" :disabled="localStats[stat.key] <= 0">−</button>
                    <div class="stat-bar-wrap">
                        <!-- Total Bar: Allocation (Color) + Talent (Dimmed Color) -->
                        <div class="stat-bar" :style="{ width: ((localStats[stat.key] + Math.max(0, talentBonus[stat.key]||0)) / 25 * 100) + '%', background: stat.color }"></div>
                    </div>
                    <span class="stat-value" :class="{'has-bonus': talentBonus[stat.key] !== 0}">
                        {{ localStats[stat.key] + (talentBonus[stat.key] || 0) }}
                    </span>
                    <button @click="modStat(stat.key, 1)" class="stat-btn" :disabled="remainingPoints <= 0">＋</button>
                </div>
            </div>
        </div>

        <div class="text-center mt-8 animate-ink-in" style="animation-delay: 0.5s;">
             <button v-if="remainingPoints === 0" @click="onStartGame" class="btn-seal">
                开启人生
            </button>
             <div v-else class="text-[var(--text-dim)] text-xs">
                请分配完所有点数
            </div>
        </div>
    </div>
</template>

<script setup>
import { computed, reactive } from 'vue';
import { useGameState } from '@/composables/useGameState';
import { UI_ICONS } from '@/utils/ui_icons';
import { STAT_META } from '@/utils/constants';
import { calculateTalentBonuses } from '@/utils/talents';

const props = defineProps({
    totalNavHeight: { type: Number, default: 60 }
});

const emit = defineEmits(['next']);
const { gameState, selectedTalents } = useGameState();

// Local stats state for allocation
const localStats = reactive({
    physique: 0,
    wisdom: 0,
    luck: 0,
    charisma: 0
});

// Calculate bonuses from selected talents
const talentBonus = computed(() => {
    // selectedTalents is an array of objects
    const names = selectedTalents.value.map(t => t.name);
    return calculateTalentBonuses(names);
});

const remainingPoints = computed(() => {
    const total = Object.values(localStats).reduce((a, b) => a + b, 0);
    return 20 - total;
});

const statConfig = Object.entries(STAT_META).map(([key, meta]) => ({ key, ...meta }));

const modStat = (key, delta) => {
    if (delta > 0 && remainingPoints.value <= 0) return;
    if (delta < 0 && localStats[key] <= 0) return;
    localStats[key] += delta;
};

const onStartGame = () => {
    // Commit FINAL stats to global state
    // Final = Allocation + Talent Bonus
    const finalStats = {};
    for (const key of Object.keys(localStats)) {
        finalStats[key] = localStats[key] + (talentBonus.value[key] || 0);
    }
    
    gameState.profile.stats = finalStats;
    
    // Record buffs locally so backend knows they are applied
    const appliedBuffs = selectedTalents.value.map(t => t.name).filter(name => {
         // Filter only those that strictly have stat bonuses? 
         // Actually, `calculateTalentBonuses` handles the 0s.
         // We should mark all selected talents as 'applied' in talent_buffs
         // to prevent backend re-application if backend logic still exists or future safety.
         return true; 
    });
    gameState.profile.talent_buffs = appliedBuffs;

    emit('next');
};
</script>

<style scoped>
/* Copy CSS from index.vue */
.step-scene { padding: 0 20px; }

.btn-seal {
    width: 140px;
    height: 44px;
    background: var(--text-highlight);
    color: #000;
    font-weight: bold;
    border: none;
    font-family: 'Noto Serif SC', serif;
    font-size: 16px;
    letter-spacing: 2px;
    cursor: pointer;
    clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
    transition: all 0.3s;
    box-shadow: 0 0 15px rgba(212, 175, 55, 0.4);
}
.btn-seal:hover {
    transform: scale(1.05);
    box-shadow: 0 0 30px rgba(212, 175, 55, 0.6);
}

.msg { margin-bottom: 32px; animation: ink-in 0.6s forwards; opacity: 0; transform: translateY(8px); }
.msg-role { font-size: 12px; color: var(--text-dim); margin-bottom: 6px; letter-spacing: 1.5px; font-family: 'Noto Serif SC', serif; }
.msg.assistant .msg-role::before { content: '◈'; color: var(--text-highlight); margin-right: 6px; font-size: 10px; }
.msg-text { font-size: 17px; text-align: justify; color: var(--text-main); line-height: 1.8; }

.stat-remaining { display: flex; align-items: center; justify-content: center; margin-bottom: 24px; gap: 12px; }
.stat-remaining-label { font-size: 14px; color: var(--text-dim); }
.stat-remaining-value { font-family: 'Noto Serif SC', serif; font-size: 24px; color: var(--text-highlight); font-weight: bold; }

.stat-list { display: flex; flex-direction: column; gap: 16px; margin-bottom: 20px; }
.stat-row { display: flex; align-items: center; justify-content: space-between; background: rgba(255, 255, 255, 0.03); padding: 12px; border-radius: 8px; border: 1px solid rgba(255, 255, 255, 0.05); }
.stat-info { display: flex; align-items: center; flex: 1; }
.icon-md { width: 100%; height: 100%; }
.stat-name { font-size: 15px; color: var(--text-main); font-weight: bold; display: flex; align-items: center; gap: 4px; }
.stat-bonus-text { font-size: 11px; color: #4ade80; font-weight: normal; }
.stat-malus-text { font-size: 11px; color: #f87171; font-weight: normal; }
.stat-desc { font-size: 11px; color: var(--text-dim); margin-top: 2px; }
.stat-controls { display: flex; align-items: center; gap: 12px; margin-left: 12px; }

.stat-btn { width: 28px; height: 28px; border-radius: 4px; border: 1px solid var(--border); background: rgba(255, 255, 255, 0.05); color: var(--text-main); display: flex; align-items: center; justify-content: center; font-size: 16px; padding: 0; cursor: pointer; }
.stat-btn:disabled { opacity: 0.3; cursor: not-allowed; }
.stat-value { width: 24px; text-align: center; font-weight: bold; color: var(--text-highlight); font-family: 'Noto Serif SC', serif; }
.stat-value.has-bonus { color: #d4af37; text-shadow: 0 0 5px rgba(212, 175, 55, 0.3); }

.stat-bar-wrap { width: 60px; height: 4px; background: #333; border-radius: 2px; overflow: hidden; }
.stat-bar { height: 100%; transition: width 0.3s; }

.animate-ink-in { animation: ink-in 0.8s forwards; opacity: 0; filter: blur(4px); transform: scale(0.95); }
@keyframes ink-in { to { opacity: 1; filter: blur(0); transform: scale(1); } }
</style>
