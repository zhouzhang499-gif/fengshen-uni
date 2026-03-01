/**
 * WebSocket 封装 — 支持断线重连、心跳保活、主动断开
 * 增强版: 无限重连 + 状态回调 + 更短心跳
 */
import { ref } from 'vue';

class GameSocket {
    constructor() {
        this.socket = null;
        this.isConnected = ref(false);
        // 重连状态 ref，供 UI 层绑定显示 "正在重连..."
        this.isReconnecting = ref(false);
        this.messageHandlers = [];
        // 状态变化回调（如 UI 弹出提示）
        this._statusCallback = null;
        this.url = '';

        // 重连相关配置 — 无限重连，延迟上限 30 秒
        this._reconnectTimer = null;
        this._reconnectAttempts = 0;
        this._maxReconnectAttempts = Infinity;
        this._reconnectDelay = 2000;    // 初始延迟 2 秒
        this._maxDelay = 30000;          // 最大延迟 30 秒
        this._shouldReconnect = false;

        // 心跳相关配置 — 15 秒保活，减少超时断连
        this._heartbeatTimer = null;
        this._heartbeatInterval = 15000;
    }

    /**
     * 连接 WebSocket
     * @param {string} url WebSocket 地址
     * @returns {Promise} 连接成功/失败
     */
    /**
     * 连接 WebSocket
     * @param {string} url WebSocket 地址
     * @param {string} deviceId 设备ID (可选)
     * @returns {Promise} 连接成功/失败
     */
    connect(url, deviceId) {
        this.url = url;
        // 如果传入了 deviceId，则拼接到 URL
        if (deviceId) {
            this.url = `${url}/${deviceId}`;
        }

        this._shouldReconnect = true;
        this._reconnectAttempts = 0;

        return new Promise((resolve, reject) => {
            // 如果已有连接，先断开
            if (this.socket && this.isConnected.value) {
                this.close();
            }

            // Uni-app WebSocket API
            this.socket = uni.connectSocket({
                url: this.url,
                complete: () => { }
            });

            this.socket.onOpen(() => {
                console.log('[WS] 连接成功:', url);
                this.isConnected.value = true;
                this._reconnectAttempts = 0;
                this._startHeartbeat();
                resolve();
            });

            this.socket.onMessage((res) => {
                try {
                    const data = JSON.parse(res.data);
                    // 心跳响应不传递给业务层
                    if (data.type === 'pong') return;
                    this.messageHandlers.forEach(handler => handler(data));
                } catch (e) {
                    console.error('[WS] 消息解析失败:', e, res.data);
                }
            });

            this.socket.onClose((res) => {
                console.warn('[WS] 连接关闭:', res);
                this.isConnected.value = false;
                this._stopHeartbeat();

                // 非主动关闭则尝试重连
                if (this._shouldReconnect) {
                    this._attemptReconnect();
                }
            });

            this.socket.onError((err) => {
                console.error('[WS] 连接错误:', err);
                this.isConnected.value = false;
                reject(err);
            });
        });
    }

    /**
     * 主动关闭连接
     */
    close() {
        this._shouldReconnect = false;
        this._stopHeartbeat();
        clearTimeout(this._reconnectTimer);

        if (this.socket) {
            try {
                this.socket.close({});
            } catch (e) {
                console.warn('[WS] 关闭时异常:', e);
            }
            this.socket = null;
        }
        this.isConnected.value = false;
    }

    /**
     * 发送消息
     */
    send(data) {
        if (this.socket && this.isConnected.value) {
            this.socket.send({
                data: JSON.stringify(data)
            });
        } else {
            console.warn('[WS] 未连接，无法发送消息');
        }
    }

    /**
     * 注册消息回调
     */
    onMessage(callback) {
        this.messageHandlers.push(callback);
    }

    /**
     * 注册状态变化回调 (用于 UI 显示重连提示)
     * @param {Function} callback 回调函数，参数为 {status, message}
     */
    onStatusChange(callback) {
        this._statusCallback = callback;
    }

    /**
     * 清除所有消息回调（防止重复注册）
     */
    clearHandlers() {
        this.messageHandlers = [];
        this._statusCallback = null;
    }

    // --- 内部方法 ---

    /**
     * 尝试断线重连
     */
    _attemptReconnect() {
        this._reconnectAttempts++;
        this.isReconnecting.value = true;

        // 指数退避: 2s, 4s, 8s... 最大 30s
        const rawDelay = this._reconnectDelay * Math.pow(2, this._reconnectAttempts - 1);
        const delay = Math.min(rawDelay, this._maxDelay);
        const msg = `将在 ${delay / 1000}s 后重连 (第 ${this._reconnectAttempts} 次)...`;
        console.log(`[WS] ${msg}`);

        // 通知 UI 层
        if (this._statusCallback) {
            this._statusCallback({ status: 'reconnecting', message: msg });
        }

        this._reconnectTimer = setTimeout(() => {
            if (!this._shouldReconnect) return;
            console.log(`[WS] 正在重连...`);
            this.connect(this.url)
                .then(() => {
                    this.isReconnecting.value = false;
                    if (this._statusCallback) {
                        this._statusCallback({ status: 'connected', message: '重连成功！' });
                    }
                })
                .catch(err => {
                    console.error('[WS] 重连失败:', err);
                });
        }, delay);
    }

    /**
     * 心跳保活
     */
    _startHeartbeat() {
        this._stopHeartbeat();
        this._heartbeatTimer = setInterval(() => {
            if (this.isConnected.value) {
                this.send({ type: 'ping' });
            }
        }, this._heartbeatInterval);
    }

    _stopHeartbeat() {
        if (this._heartbeatTimer) {
            clearInterval(this._heartbeatTimer);
            this._heartbeatTimer = null;
        }
    }
}

export const gameSocket = new GameSocket();
