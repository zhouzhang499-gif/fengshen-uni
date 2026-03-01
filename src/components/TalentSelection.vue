<template>
    <div class="step-scene" :style="{ paddingTop: (totalNavHeight + 60) + 'px' }">
        <div class="msg assistant animate-ink-in" style="animation-delay: 0.1s;">
            <div class="msg-role">鸿钧</div>
            <div class="msg-text">
                天道无常，请赐予汝三道气运。
            </div>
        </div>
        
        <div class="card-grid animate-ink-in" style="animation-delay: 0.3s;">
            <div v-for="(t, idx) in talentPool" :key="idx" @click="toggleTalent(t)"
                 :class="['card', isSelected(t) ? 'selected' : '', t.rarity === 'SSR' ? 'card-ssr' : '']">
                <div class="card-title">{{ t.name }} <span class="text-xs opacity-50 ml-1">{{ t.rarity }}</span></div>
                <div class="card-desc">{{ t.desc }}</div>
            </div>
        </div>
        
        <div class="text-center mt-6 animate-ink-in" style="animation-delay: 0.5s;">
            <button v-if="selectedTalents.length === 3" @click="onConfirm" class="btn-qi">
                确认天命 (3/3)
            </button>
            <div v-else class="text-[var(--text-dim)] text-xs">
                请选择 3 个天赋
            </div>
        </div>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useGameState } from '@/composables/useGameState';

const props = defineProps({
    totalNavHeight: { type: Number, default: 60 }
});

const emit = defineEmits(['next']);
const { talentPool, selectedTalents } = useGameState();

const toggleTalent = (t) => {
  const idx = selectedTalents.value.indexOf(t);
  if (idx > -1) selectedTalents.value.splice(idx, 1);
  else {
    if (selectedTalents.value.length < 3) selectedTalents.value.push(t);
  }
};

const isSelected = (t) => selectedTalents.value.includes(t);

const onConfirm = () => {
    emit('next');
};
</script>

<style scoped>
/* Copy CSS from index.vue */
.step-scene {
    padding: 0 20px;
}

.btn-qi {
    background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%);
    border: 1px solid var(--text-highlight);
    color: var(--text-highlight);
    padding: 10px 30px;
    font-family: 'Noto Serif SC', serif;
    font-size: 16px;
    letter-spacing: 2px;
    cursor: pointer;
    box-shadow: 0 0 10px rgba(212, 175, 55, 0.2);
    transition: all 0.3s ease;
}

.btn-qi:hover {
    background: var(--text-highlight);
    color: #000;
    box-shadow: 0 0 20px rgba(212, 175, 55, 0.4);
    transform: translateY(-2px);
}

.msg {
    margin-bottom: 32px;
    animation: ink-in 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
    opacity: 0;
    transform: translateY(8px);
}

.msg-role {
    font-size: 12px;
    color: var(--text-dim);
    margin-bottom: 6px;
    letter-spacing: 1.5px;
    font-family: 'Noto Serif SC', serif;
}
.msg.assistant .msg-role::before {
    content: '◈';
    color: var(--text-highlight);
    margin-right: 6px;
    font-size: 10px;
}
.msg-text {
    font-size: 17px;
    text-align: justify;
    word-break: break-all;
    color: var(--text-main);
    line-height: 1.8;
}

.card-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-top: 16px;
    margin-bottom: 10px;
}

.card {
    background: rgba(26, 26, 26, 0.8);
    border: 1px solid rgba(212, 175, 55, 0.12);
    padding: 16px;
    border-radius: 8px;
    cursor: pointer;
    text-align: center;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    backdrop-filter: blur(6px);
}

.card.selected {
    border-color: var(--text-highlight);
    background: rgba(212, 175, 55, 0.12);
    box-shadow: 0 0 16px rgba(212, 175, 55, 0.15);
    animation: spirit-breathe 3s ease-in-out infinite;
}

.card-title {
    font-weight: bold;
    color: var(--text-main);
    font-size: 15px;
    margin-bottom: 6px;
    font-family: 'Noto Serif SC', serif;
}

.card-desc {
    font-size: 12px;
    color: var(--text-dim);
    line-height: 1.4;
}

.card-ssr {
    border-color: #d4af37 !important;
    box-shadow: 0 0 12px rgba(212, 175, 55, 0.3);
    position: relative;
}
.card-ssr::before {
    content: '★';
    position: absolute;
    top: 6px;
    right: 8px;
    color: #d4af37;
    font-size: 14px;
}

@keyframes spirit-breathe {
    0%, 100% { box-shadow: 0 0 16px rgba(212, 175, 55, 0.15); border-color: rgba(212, 175, 55, 0.6); }
    50% { box-shadow: 0 0 25px rgba(212, 175, 55, 0.3); border-color: rgba(212, 175, 55, 1); }
}

.animate-ink-in {
    animation: ink-in 0.8s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
    opacity: 0;
    filter: blur(4px);
    transform: scale(0.95);
}

@keyframes ink-in {
    to {
        opacity: 1;
        filter: blur(0);
        transform: scale(1);
    }
}
</style>
