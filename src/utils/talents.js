export const TALENTS = {
    "SSR": [
        { "name": "天命之子", "desc": "所有检定成功率+20%，机缘+10", "stat_bonus": { "luck": 10 } },
        { "name": "轮回者", "desc": "保留上一世10%的修为，知晓部分天机", "stat_bonus": { "wisdom": 5, "luck": 3 } },
        { "name": "先天道体", "desc": "修炼速度翻倍，突破境界无瓶颈", "stat_bonus": { "physique": 5, "wisdom": 5 } },
        { "name": "皇族血脉", "desc": "人皇之气护体，殷商阵营好感度+50", "stat_bonus": { "charisma": 5, "physique": 3 } },
        { "name": "倾国倾城", "desc": "魅力值+15，异性NPC初见好感度极高", "stat_bonus": { "charisma": 15 } }
    ],
    "SR": [
        { "name": "天妒英才", "desc": "悟性极高，但每10回合扣除最大气血", "stat_bonus": { "wisdom": 8 } },
        { "name": "仙缘深厚", "desc": "开局携带一件SR级法宝", "stat_bonus": { "luck": 5, "charisma": 3 } },
        { "name": "剑心通明", "desc": "剑修功法威力+30%", "stat_bonus": { "physique": 3, "wisdom": 3 } },
        { "name": "凶神恶煞", "desc": "战斗力+10%，但魅力-5", "stat_bonus": { "physique": 5, "charisma": -5 } },
        { "name": "丹道奇才", "desc": "炼丹成功率翻倍", "stat_bonus": { "wisdom": 4 } },
        { "name": "阵法大师", "desc": "可识别并破解阵法", "stat_bonus": { "wisdom": 5 } }
    ],
    "R": [
        { "name": "力大无穷", "desc": "体魄+5", "stat_bonus": { "physique": 5 } },
        { "name": "过目不忘", "desc": "悟性+5", "stat_bonus": { "wisdom": 5 } },
        { "name": "福星高照", "desc": "机缘+5", "stat_bonus": { "luck": 5 } },
        { "name": "身轻如燕", "desc": "逃跑成功率+10%，体魄+2", "stat_bonus": { "physique": 2 } },
        { "name": "皮糙肉厚", "desc": "受到伤害减少5%，体魄+3", "stat_bonus": { "physique": 3 } },
        { "name": "巧舌如簧", "desc": "说服NPC成功率+10%，魅力+3", "stat_bonus": { "charisma": 3 } }
    ]
};

// Pre-process map for quick lookup
export const TALENT_MAP = {};
export const TALENT_BONUS_MAP = {};

Object.entries(TALENTS).forEach(([rarity, list]) => {
    list.forEach(t => {
        t.rarity = rarity; // Ensure rarity is in object
        TALENT_MAP[t.name] = t;
        TALENT_BONUS_MAP[t.name] = t.stat_bonus || {};
    });
});

/**
 * Draw random unique talents
 * @param {number} count 
 * @returns {Array} Array of talent objects
 */
export function drawTalents(count = 3) {
    const probs = { "SSR": 0.05, "SR": 0.25, "R": 0.70 };
    const result = [];
    const seenNames = new Set();
    let attempts = 0;
    const maxAttempts = count * 5;

    while (result.length < count && attempts < maxAttempts) {
        attempts++;
        const r = Math.random();
        let rarity = "R";
        if (r < probs["SSR"]) rarity = "SSR";
        else if (r < probs["SSR"] + probs["SR"]) rarity = "SR";

        const pool = TALENTS[rarity];
        if (!pool || pool.length === 0) continue;

        const talent = pool[Math.floor(Math.random() * pool.length)];

        if (seenNames.has(talent.name)) continue;

        seenNames.add(talent.name);
        result.push({ ...talent, rarity }); // Clone to avoid mutation
    }

    return result;
}

/**
 * Calculate total bonus stats from a list of talent names
 * @param {string[]} talentNames 
 * @returns {Object} { physique: 0, wisdom: 0, ... }
 */
export function calculateTalentBonuses(talentNames) {
    const total = { physique: 0, wisdom: 0, luck: 0, charisma: 0 };
    if (!talentNames || !Array.isArray(talentNames)) return total;

    talentNames.forEach(name => {
        const bonus = TALENT_BONUS_MAP[name];
        if (bonus) {
            Object.entries(bonus).forEach(([stat, val]) => {
                if (total[stat] !== undefined) total[stat] += val;
            });
        }
    });
    return total;
}
