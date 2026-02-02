// background.js - WebSocket Client (最终版)

let socket = null;
let reconnectInterval = 5000;

// 初始化角标
chrome.runtime.onInstalled.addListener(() => {
    chrome.action.setBadgeText({ text: 'OFF' });
    chrome.action.setBadgeBackgroundColor({ color: '#9E9E9E' });
    connect();
});

// Keep-Alive
chrome.alarms.create('keep-alive', { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener((alarm) => {
    if (alarm.name === 'keep-alive') {
        if (!socket || socket.readyState !== WebSocket.OPEN) {
            connect();
        }
    }
});

function broadcastToContent(message) {
    chrome.tabs.query({}, (tabs) => {
        tabs.forEach(tab => {
            chrome.tabs.sendMessage(tab.id, message).catch(() => {});
        });
    });
}

function connect() {
    if (socket && (socket.readyState === WebSocket.CONNECTING || socket.readyState === WebSocket.OPEN)) {
        return;
    }

    try {
        socket = new WebSocket('ws://127.0.0.1:19527');
    } catch (e) {
        return;
    }

    socket.onopen = () => {
        chrome.action.setBadgeText({ text: 'ON' });
        chrome.action.setBadgeBackgroundColor({ color: '#4CAF50' });
    };

    socket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (data.action === 'toggle_video') {
                broadcastToContent({action: 'toggle_video'});
            }
        } catch (e) {}
    };

    socket.onclose = () => {
        chrome.action.setBadgeText({ text: 'OFF' });
        chrome.action.setBadgeBackgroundColor({ color: '#F44336' });
    };

    socket.onerror = () => {
        socket.close();
    };
}

// 监听状态查询
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'get_status') {
        // 尝试连接一下
        if (!socket || socket.readyState !== WebSocket.OPEN) connect();
        sendResponse({});
    }
});

connect();
