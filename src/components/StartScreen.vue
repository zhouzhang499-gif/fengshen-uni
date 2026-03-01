<template>
    <div class="start-screen">
        <div class="start-content">
            <!-- 主标题 -->
            <h1 class="start-title animate-ink-in" style="animation-delay: 0.2s;">
                道友请留步
            </h1>

            <!-- 装饰分隔线 -->
            <div class="start-divider animate-ink-in" style="animation-delay: 0.6s;">
                <span class="divider-line"></span>
                <span class="divider-gem">◇</span>
                <span class="divider-line"></span>
            </div>

            <!-- 副标题 -->
            <div class="start-subtitle animate-ink-in" style="animation-delay: 0.9s;">
                AI 驱动的修仙文字冒险模拟器
            </div>

            <!-- 道号输入 -->
            <div class="start-input-group animate-ink-in" style="animation-delay: 1.2s;">
                <label class="start-input-label">请输入尊姓大名</label>
                <div class="start-input-wrap">
                    <input v-model="inputName" type="text" 
                           class="start-input" 
                           placeholder="道号">
                    <div class="start-input-glow"></div>
                </div>
            </div>

            <!-- 印章按钮 -->
            <button @click="onStart" 
                    class="start-seal-btn animate-ink-in" style="animation-delay: 1.5s;">
                <span class="seal-text">入世轮回</span>
                <div class="seal-glow"></div>
            </button>
        </div>
    </div>
</template>

<script setup>
import { ref } from 'vue';

const emit = defineEmits(['next']);
const inputName = ref('');

const onStart = () => {
    if (!inputName.value) return;
    emit('next', inputName.value);
};
</script>

<style scoped>
/* 启动页样式 (From index.vue) */
.start-screen {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 100;
}

.start-content {
    text-align: center;
    width: 100%;
    max-width: 400px;
    padding: 20px;
}

.start-title {
    font-family: 'Noto Serif SC', serif;
    font-size: 42px;
    font-weight: 900;
    color: var(--text-highlight);
    margin-bottom: 20px;
    letter-spacing: 4px;
    text-shadow: 0 0 20px rgba(212, 175, 55, 0.4);
}

.start-divider {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 15px;
    margin: 20px 0;
    opacity: 0.8;
}

.divider-line {
    width: 60px;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--text-dim), transparent);
}

.divider-gem {
    color: var(--text-highlight);
    font-size: 14px;
}

.start-subtitle {
    font-size: 14px;
    color: var(--text-dim);
    margin-bottom: 60px;
    letter-spacing: 2px;
    text-transform: uppercase;
}

/* 输入框组 */
.start-input-group {
    margin-bottom: 50px;
}

.start-input-label {
    display: block;
    font-size: 12px;
    color: var(--text-dim);
    margin-bottom: 12px;
    letter-spacing: 1px;
}

.start-input-wrap {
    position: relative;
    width: 200px;
    margin: 0 auto;
}

.start-input {
    width: 100%;
    background: transparent;
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.2);
    color: var(--text-main);
    font-size: 24px;
    text-align: center;
    padding: 10px;
    font-family: 'Noto Serif SC', serif;
    transition: all 0.3s;
    outline: none;
    border-radius: 0; /* Remove default border-radius */
}

.start-input:focus {
    border-bottom-color: var(--text-highlight);
}

.start-input-glow {
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 0;
    height: 1px;
    background: var(--text-highlight);
    box-shadow: 0 0 10px var(--text-highlight);
    transition: width 0.4s ease;
}

.start-input:focus + .start-input-glow {
    width: 100%;
}

/* 印章按钮 */
.start-seal-btn {
    position: relative;
    width: 120px;
    height: 120px;
    margin: 0 auto;
    background: transparent;
    border: 4px double rgba(212, 175, 55, 0.6);
    border-radius: 8px; /* Slightly more rounded for square */
    display: flex;
    justify-content: center;
    align-items: center;
    cursor: pointer;
    transition: all 0.5s cubic-bezier(0.2, 0.8, 0.2, 1);
    /* transform: rotate(45deg); removed */
}

.start-seal-btn:hover {
    border-color: var(--text-highlight);
    transform: scale(1.05); /* Removed rotate */
    background: rgba(212, 175, 55, 0.1);
    box-shadow: 0 0 30px rgba(212, 175, 55, 0.2);
}

.seal-text {
    display: block;
    /* transform: rotate(-45deg); removed */
    font-family: 'Noto Serif SC', serif;
    font-size: 20px;
    font-weight: bold;
    color: var(--text-main);
    letter-spacing: 4px;
    writing-mode: vertical-rl;
    text-orientation: upright;
}

.seal-glow {
    position: absolute;
    top: 50%;
    left: 50%;
    width: 100%;
    height: 100%;
    transform: translate(-50%, -50%);
    box-shadow: 0 0 20px rgba(212, 175, 55, 0);
    transition: 0.3s;
}

.start-seal-btn:hover .seal-glow {
    box-shadow: 0 0 40px rgba(212, 175, 55, 0.3);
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
