/**
 * B站画中画侧键控制插件 - Content Script (最终版)
 */

(function() {
    'use strict';

    // === 注入主世界脚本 ===
    function injectScript() {
        try {
            const script = document.createElement('script');
            script.src = chrome.runtime.getURL('inject.js');
            script.onload = function() {
                this.remove();
            };
            (document.head || document.documentElement).appendChild(script);
        } catch (e) {
            console.error('[B站侧键助手] 注入失败:', e);
        }
    }
    // 延迟确保稳定
    setTimeout(injectScript, 1000);

    // === 消息监听 ===
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        if (request.action === 'toggle_video') {
            // 转发给 Main World
            window.postMessage({ action: 'BRIDGE_TOGGLE_VIDEO' }, '*');
        }
    });

})();
