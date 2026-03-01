<template>
    <div class="game-chat-root">
        <!-- === 聊天区 (中间流动) === -->
        
        <!-- #ifdef H5 -->
        <div class="chat-container game-mode" id="chat-container">
            <!-- 游戏日志流 -->
            <div v-for="(log, idx) in logs" :key="idx" class="msg" :class="log.isUser ? 'user' : 'assistant'">
                <div class="msg-role">{{ log.isUser ? gameState.profile.name : '鸿钧' }}</div>
                <div class="msg-text" v-if="log.finished || log.isUser" v-html="formatContent(log.content)"></div>
                <div class="msg-text" v-else>
                    {{ log.content }}<span class="animate-pulse">_</span>
                </div>
            </div>

            <!-- 推衍中加载动画 -->
            <div v-if="isAnalyzing" class="analyzing-container">
                <div class="monitor-loading"></div>
                <div class="analyzing-text">天道推衍中...</div>
            </div>

            <!-- 建议选项 (Inline) -->
            <div v-if="suggestions.length > 0 && !isAnalyzing" class="sug-inline-box">
                <div v-for="(s, idx) in suggestions" :key="idx" 
                     class="sug-card" :class="s.type || 'rest'" 
                     @click="sendAction(s.text || s)">
                    <div class="sug-text">{{ s.text || s }}</div>
                    <div class="sug-desc" v-if="s.desc">{{ s.desc }}</div>
                </div>
            </div>
            
            <!-- 底部垫高 -->
            <div class="h-24"></div>
        </div>
        <!-- #endif -->

        <!-- #ifdef MP-WEIXIN -->
        <scroll-view 
            class="chat-container game-mode" 
            scroll-y 
            :scroll-top="scrollTop" 
            scroll-with-animation
            :show-scrollbar="false"
        >
            <div class="chat-inner-padding">
                <!-- 游戏日志流 -->
                <div v-for="(log, idx) in logs" :key="idx" class="msg" :class="log.isUser ? 'user' : 'assistant'">
                    <div class="msg-role">{{ log.isUser ? gameState.profile.name : '鸿钧' }}</div>
                    <div class="msg-text" v-if="log.finished || log.isUser">
                        <rich-text :nodes="formatContentMP(log.content)" class="rich-text-content"></rich-text>
                    </div>
                    <div class="msg-text" v-else>
                        {{ log.content }}<span class="animate-pulse">_</span>
                    </div>
                </div>

                <!-- 推衍中加载动画 -->
                <div v-if="isAnalyzing" class="analyzing-container">
                    <div class="monitor-loading"></div>
                    <div class="analyzing-text">天道推衍中...</div>
                </div>

                <!-- 建议选项 (Inline) -->
                <div v-if="suggestions.length > 0 && !isAnalyzing" class="sug-inline-box">
                    <div v-for="(s, idx) in suggestions" :key="idx" 
                         class="sug-card" :class="s.type || 'rest'" 
                         @click="sendAction(s.text || s)">
                        <div class="sug-text">{{ s.text || s }}</div>
                        <div class="sug-desc" v-if="s.desc">{{ s.desc }}</div>
                    </div>
                </div>
                
                <!-- 底部垫高 -->
                <div class="h-24"></div>
            </div>
        </scroll-view>
        <!-- #endif -->

        <!-- [NEW] 底部云雾遮罩 -->
        <div class="bottom-mist"></div>

        <!-- ... rest of template ... -->
        <div class="command-deck">
            <!-- ... -->
            <div class="input-row">
                <div class="undo-btn" @click="rollback" v-if="!isTyping && logs.length > 1">
                    <image :src="UI_ICONS.undo" class="icon-sm" mode="aspectFit" />
                </div>
                <input v-model="userInput" @confirm="sendAction(userInput)" type="text" 
                       class="main-input" placeholder="输入你的行动..." :disabled="isTyping" />
                <button class="send-btn" @click="sendAction(userInput)" :disabled="isTyping || !userInput">
                    发送
                </button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, nextTick, watch, onMounted } from 'vue';
import { useGameState } from '@/composables/useGameState';
import { useGameSocket } from '@/composables/useGameSocket';
import { UI_ICONS } from '@/utils/ui_icons';

const { gameState, logs, suggestions, isTyping, isAnalyzing, eventHooks } = useGameState();
const gameSocket = useGameSocket();
const userInput = ref('');
const scrollTop = ref(0); // For MP scrolling

// MP Format Content ensuring simple nodes safe for rich-text
const formatContentMP = (text) => {
    if (!text) return '';
    let clean = formatContent(text); // Reuse basic cleaning
    // Replace <br> with proper line breaks if needed, or keep for rich-text
    // rich-text supports <br>, <b>, <span> style
    return clean;
};

const formatContent = (text) => {
  if (!text) return '';
  let clean = text.split(/(-+\s*JSON\s*START\s*-+)|(<data)/i)[0];
  const jsonIdx = clean.search(/\{\s*"suggestions":/);
  if (jsonIdx > -1) {
      clean = clean.substring(0, jsonIdx);
  }
  clean = clean.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  clean = clean.replace(/\n/g, '<br>');
  return clean.replace(/\*\*(.*?)\*\*/g, '<span style="color:#FFD700; font-weight:bold;">$1</span>');
};

const sendAction = (content) => {
  if (!content) return;
  isTyping.value = true;
  userInput.value = '';
  suggestions.value = []; 

  logs.value.push({ 
    interaction_count: gameState.profile.interaction_count, 
    content: content, 
    finished: true,
    isUser: true 
  });

  logs.value.push({ 
    interaction_count: gameState.profile.interaction_count || 1, 
    content: '', 
    finished: false,
    isUser: false
  });
  
  const recentHistory = logs.value
    .filter(l => l.finished)
    .slice(-6)
    .map(l => ({
      role: l.isUser ? 'user' : 'assistant',
      content: l.content
    }));

  gameSocket.send({
    type: 'action',
    content: content,
    profile: JSON.parse(JSON.stringify(gameState.profile)),  // 深拷贝去除响应式包装
    history: recentHistory
  });
  
  scrollToBottom();
};

const rollback = () => {
    uni.showModal({
        title: '月光宝盒',
        content: '是否消耗月光，回到过去？(当前回合已发生的事将重置)',
        success: (res) => {
            if (res.confirm) {
                gameSocket.send({ type: 'rollback' });
            }
        }
    });
};

const scrollToBottom = () => {
    nextTick(() => {
        // #ifdef H5
        const el = document.getElementById('chat-container');
        if (el) el.scrollTop = el.scrollHeight;
        // #endif
        
        // #ifdef MP-WEIXIN
        // For scroll-view, we just increment scrollTop to a large value
        // Or simpler: generate a new value to trigger watch
        scrollTop.value = 99999 + Math.random(); 
        // Note: Adding random helps ensure value change triggering update
        // #endif
    });
};

// Register hook
eventHooks.onScrollToBottom = scrollToBottom;

// Watch logs to scroll
watch(() => logs.value.length, scrollToBottom);
</script>

<style scoped>
/* Copy CSS from index.vue */
.game-chat-root {
    width: 100%;
    height: 100%;
}

.chat-container {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    /* #ifndef MP-WEIXIN */
    overflow-y: auto;
    padding-left: 20px;
    padding-right: 20px;
    padding-top: 80px; /* Space for HUD */
    padding-bottom: 240px; /* Space for Deck */
    /* #endif */
    z-index: 10;
}

/* MP: Scroll View Inner Padding */
.chat-inner-padding {
    padding-left: 20px;
    padding-right: 20px;
    padding-top: 80px;
    padding-bottom: 240px;
    min-height: 100%; /* Ensure content fills */
}

.bottom-mist {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    height: 300px;
    background: linear-gradient(to top, rgba(0,0,0,1) 0%, rgba(0,0,0,0.8) 40%, rgba(0,0,0,0) 100%);
    pointer-events: none;
    z-index: 20;
    opacity: 0.9;
}

.command-deck {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: linear-gradient(to top, rgba(15, 15, 15, 1) 0%, rgba(15, 15, 15, 0.95) 40%, rgba(15, 15, 15, 0) 100%);
    padding: 20px 20px calc(30px + env(safe-area-inset-bottom)) 20px;
    z-index: 60;
    max-width: 640px;
    margin: 0 auto;
}

.input-row {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #181818;
    border: 1px solid var(--border);
    padding: 8px 16px;
    border-radius: 30px;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
}

.main-input {
    flex: 1;
    background: transparent;
    border: none;
    color: #fff;
    font-size: 16px;
    padding: 5px 0;
    outline: none;
}

.send-btn {
    color: var(--text-highlight);
    font-weight: bold;
    font-size: 16px;
    cursor: pointer;
    background: none;
    border: none;
    padding: 5px 8px;
    white-space: nowrap;
}
.send-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.undo-btn {
    display: flex;
    align-items: center;
    color: var(--text-dim);
    padding-right: 8px;
    border-right: 1px solid #333;
    cursor: pointer;
    transition: color 0.2s;
}
.undo-btn:hover { color: #ffd700; }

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
.msg.assistant .msg-role::before { content: '◈'; color: var(--text-highlight); margin-right: 6px; font-size: 10px; }
.msg.user .msg-role { display: none; }

.msg-text {
    font-size: 17px;
    text-align: justify;
    word-break: break-all;
}
/* Rich Text Styles */
.rich-text-content {
    color: var(--text-main); 
    line-height: 1.8;
}

.msg.assistant .msg-text { color: var(--text-main); line-height: 1.8; }
.msg.user .msg-text { color: #bbb; text-align: right; font-style: italic; }

.sug-inline-box {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 20px;
    animation: fade-in-up 0.4s ease-out;
}

.sug-card {
    background: rgba(30, 30, 30, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.05);
    padding: 12px 16px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    border-left: 3px solid transparent;
}
.sug-card:hover { background: rgba(40, 40, 40, 0.8); transform: translateX(4px); }
.sug-card.rest { border-left-color: #4CAF50; }
.sug-card.fight { border-left-color: #f44336; }
.sug-card.event { border-left-color: #FFC107; }

.sug-text { font-size: 15px; color: var(--text-main); font-weight: 500; }
.sug-desc { font-size: 12px; color: var(--text-dim); margin-top: 4px; }

@keyframes ink-in { to { opacity: 1; transform: translateY(0); } }
@keyframes fade-in-up { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

.icon-sm { width: 16px; height: 16px; }

/* Loading Animation */
.analyzing-container {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
    animation: fade-in 0.3s ease-out;
}

.monitor-loading {
    width: 16px;
    height: 16px;
    border: 2px solid rgba(255, 215, 0, 0.2);
    border-top-color: var(--text-highlight); /* Gold */
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

.analyzing-text {
    font-size: 14px;
    color: var(--text-dim);
    letter-spacing: 1px;
    animation: pulse 1.5s ease-in-out infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }
@keyframes pulse { 0%, 100% { opacity: 0.6; } 50% { opacity: 1; } }
@keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
</style>
