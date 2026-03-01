/**
 * 全局配置 — 统一管理 API 地址和端口
 * 支持 H5 / 微信小程序 双端自动切换
 *
 * 注意：使用 let + 条件编译赋值，避免 IDE 报"重复声明"错误
 */

// API 端口


// 先声明，再在条件编译块中赋值
let API_BASE = '';
let WS_BASE = '';

// === 按平台条件编译 ===

// #ifdef H5
const isDev = process.env.NODE_ENV === 'development';
const HOST = window.location.hostname;
const PORT = isDev ? 8000 : (window.location.port || 80);
API_BASE = `http://${HOST}:${PORT}`;
WS_BASE = `ws://${HOST}:${PORT}`;
// #endif

// #ifdef MP-WEIXIN
const isMpDev = process.env.NODE_ENV === 'development';
if (isMpDev) {
    // === 本地调试配置 ===
    // 手机真机预览需满足：
    // 1. 手机与电脑连同一个 Wi-Fi
    // 2. 微信开发者工具勾选 "不校验合法域名"
    const LAN_IP = '192.168.2.47'; // 本机 IP
    API_BASE = `http://${LAN_IP}:8000`;
    WS_BASE = `ws://${LAN_IP}:8000`;
} else {
    // === 生产环境配置 ===
    // 小程序强制 HTTPS/WSS，填入你的服务器域名
    const MP_HOST = 'your-server.com';
    API_BASE = `https://${MP_HOST}`;
    WS_BASE = `wss://${MP_HOST}`;
}
// #endif

export { API_BASE, WS_BASE };
