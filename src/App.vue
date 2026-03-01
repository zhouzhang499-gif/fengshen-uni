<script>
export default {
  onLaunch: function () {
    console.log('App Launch')
  },
  onShow: function () {
    console.log('App Show')
  },
  onHide: function () {
    console.log('App Hide')
  },
}
</script>

<style>
/* 每个页面公共css */
@import "tailwindcss/base";
@import "tailwindcss/components";
@import "tailwindcss/utilities";

:root {
    --bg-color: #0f0f0f;
    --text-main: #d4d4d4;
    --text-highlight: #d4af37; /* 香槟金 */
    --text-dim: #888888;
    --border: #333333;
    --accent-red: #8b3a3a;
    --drawer-bg: #1a1a1a;
    --font-serif: "Noto Serif SC", "Songti SC", serif;
    --safe-area-bottom: env(safe-area-inset-bottom, 20px);
}

page {
    background-color: var(--bg-color);
    color: var(--text-main);
    font-family: var(--font-serif);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    line-height: 1.75;
    height: 100%; /* Ensure full height */
    display: flex;
    flex-direction: column;
}

/* 全局极简滚动条 */
::-webkit-scrollbar {
    width: 4px;
    height: 4px;
}
::-webkit-scrollbar-track {
    background: var(--bg-color); 
}
::-webkit-scrollbar-thumb {
    background: #333; 
    border-radius: 2px;
}
::-webkit-scrollbar-thumb:hover {
    background: #555; 
}
</style>
