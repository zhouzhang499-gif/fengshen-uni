import { reactive, computed } from 'vue';

// 核心游戏数据 (需持久化)
const gameData = reactive({
    profile: {
        name: '',
        talents: [],
        stats: { physique: 0, wisdom: 0, luck: 0, charisma: 0 },
        inventory: [],
        equipped: [], // [BUG-6 Fix] Initialize equipped array
        realm: '凡人',
        lifespan: 100,
        age: 16,
        current_time: 0, // 0 = 帝辛1年
        current_time_display: '帝辛1年',
        karma: 0,
        interaction_count: 0,
        current_mood: '平静',
        world_flags: [],
        world_log: [],
        memory: { key_npcs: [], events: [], world_impact: [], summary: '' },
        npc_states: {},
        talent_buffs: [], // Track applied talent bonuses
        effectiveStats: null // For UI display with bonuses
    },
    // 天赋池数据 (临时但属于数值得范畴)
    talentPool: [],
    selectedTalents: [],
    // 境界突破临时数据
    realmUpInfo: null,
    // 天赋详情映射 (Name -> Desc)
    talentMap: {},
});

// 计算属性：是否游戏结束
const isGameOver = computed(() => {
    return gameData.profile.age >= gameData.profile.lifespan;
});

export function useGameData() {

    const resetData = () => {
        Object.assign(gameData.profile, {
            name: '', karma: 0,
            stats: { physique: 0, wisdom: 0, luck: 0, charisma: 0 },
            stats: { physique: 0, wisdom: 0, luck: 0, charisma: 0 },
            interaction_count: 0, realm: '凡人', talents: [], inventory: [], equipped: [],
            age: 16, lifespan: 100, current_time: 0,
            current_time_display: '帝辛1年',
            current_mood: '平静',
            world_flags: [],
            world_log: [],
            memory: { key_npcs: [], events: [], world_impact: [], summary: '' },
            npc_states: {},
            talent_buffs: []
        });
        gameData.profile.effectiveStats = null;
        gameData.talentPool = [];
        gameData.selectedTalents = [];
        gameData.realmUpInfo = null;
    };

    // 更新 Profile 部分字段
    const updateProfile = (updates) => {
        Object.keys(updates).forEach(key => {
            if (key in gameData.profile) {
                // 特殊处理 stats，防止覆盖 effectiveStats
                if (key === 'stats' && updates.effective_stats) return;
                gameData.profile[key] = updates[key];
            }
        });

        // 单独处理 effectiveStats
        if (updates.effective_stats) {
            gameData.profile.effectiveStats = updates.effective_stats;
        }
    };

    return {
        gameData,
        isGameOver, // 导出计算属性
        resetData,
        updateProfile
    };
}
