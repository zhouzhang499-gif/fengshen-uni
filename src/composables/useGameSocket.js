import { ref } from 'vue';

// Singleton Pattern: 模块级状态，全局唯一 WebSocket 连接
// 所有调用 useGameSocket() 的组件共享同一个连接实例
const socketTask = ref(null);
const isConnected = ref(false);
const messageHandlers = ref([]);
const statusHandlers = ref([]);

// Reconnection State
const reconnectCount = ref(0);
const maxReconnectAttempts = 5;
const baseReconnectDelay = 1000;
let reconnectTimer = null;
let shouldReconnect = true; // Set to false when user manually disconnects
let lastUrl = '';

// Heartbeat State
const heartbeatInterval = 30000; // 30 seconds
let heartbeatTimer = null;

export function useGameSocket() {

    const notifyStatus = (status, message) => {
        statusHandlers.value.forEach(handler => handler({ status, message }));
    };

    /**
     * Connect to the WebSocket server
     * @param {string} url - WebSocket URL
     */
    const connect = (url) => {
        return new Promise((resolve, reject) => {
            if (isConnected.value) {
                resolve(socketTask.value);
                return;
            }

            lastUrl = url;
            shouldReconnect = true; // Allow reconnection

            socketTask.value = uni.connectSocket({
                url: url,
                success: () => console.log('WebSocket Connection Initiated'),
                fail: (err) => {
                    console.error('WebSocket Connection Failed', err);
                    handleConnectionFailure();
                    reject(err);
                }
            });

            socketTask.value.onOpen(() => {
                console.log('WebSocket Connected');
                isConnected.value = true;
                reconnectCount.value = 0; // Reset retry count
                if (reconnectTimer) clearTimeout(reconnectTimer);

                startHeartbeat(); // Start Ping Loop

                notifyStatus('connected', 'Connected to server');
                resolve(socketTask.value);
            });

            socketTask.value.onMessage((res) => {
                let data = res.data;
                if (typeof data === 'string') {
                    try {
                        data = JSON.parse(data);
                    } catch (e) {
                        console.error('JSON Parse Error:', e);
                        return;
                    }
                }
                messageHandlers.value.forEach(handler => handler(data));
            });

            socketTask.value.onClose(() => {
                console.log('WebSocket Closed');
                stopHeartbeat(); // Stop Ping Loop
                isConnected.value = false;
                socketTask.value = null;

                if (shouldReconnect) {
                    notifyStatus('reconnecting', 'Connection lost, reconnecting...');
                    attemptReconnect();
                } else {
                    notifyStatus('disconnected', 'Connection closed');
                }
            });

            socketTask.value.onError((err) => {
                console.error('WebSocket Error', err);
                stopHeartbeat(); // Stop Ping Loop
                isConnected.value = false;

                if (shouldReconnect) {
                    attemptReconnect();
                } else {
                    notifyStatus('error', 'Connection error');
                    reject(err);
                }
            });
        });
    };

    const attemptReconnect = () => {
        if (reconnectCount.value >= maxReconnectAttempts) {
            notifyStatus('error', 'Max reconnection attempts reached');
            return;
        }

        const delay = baseReconnectDelay * Math.pow(2, reconnectCount.value);
        console.log(`Attempting reconnect in ${delay}ms (Attempt ${reconnectCount.value + 1}/${maxReconnectAttempts})`);

        reconnectTimer = setTimeout(() => {
            reconnectCount.value++;
            connect(lastUrl).catch(() => {
                // If connect fails immediately (e.g. network down), ensure we try again
                // process is handled by 'fail' callback or 'onError'
            });
        }, delay);
    };

    const handleConnectionFailure = () => {
        if (shouldReconnect) {
            attemptReconnect();
        }
    };

    const startHeartbeat = () => {
        stopHeartbeat();
        heartbeatTimer = setInterval(() => {
            if (isConnected.value && socketTask.value) {
                send({ type: 'ping' });
            }
        }, heartbeatInterval);
    };

    const stopHeartbeat = () => {
        if (heartbeatTimer) clearInterval(heartbeatTimer);
        heartbeatTimer = null;
    };

    /**
     * Send message to server
     */
    const send = (data) => {
        if (!isConnected.value || !socketTask.value) {
            console.warn('WebSocket not connected, cannot send message');
            // Optional: Queue message? For now just drop or warn.
            return;
        }
        const msg = typeof data === 'string' ? data : JSON.stringify(data);
        socketTask.value.send({ data: msg });
    };

    const onMessage = (callback) => messageHandlers.value.push(callback);
    const onStatusChange = (callback) => statusHandlers.value.push(callback);

    const clearHandlers = () => {
        messageHandlers.value = [];
        statusHandlers.value = [];
    };

    const close = () => {
        shouldReconnect = false; // Disable auto-reconnect
        if (reconnectTimer) clearTimeout(reconnectTimer);
        stopHeartbeat();

        if (socketTask.value) {
            socketTask.value.close();
        }
    };

    return {
        connect,
        send,
        onMessage,
        onStatusChange,
        clearHandlers,
        close,
        isConnected
    };
}
