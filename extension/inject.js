/**
 * B站侧键助手 - Main World Injected Script (最终版)
 * 运行在页面主上下文中
 */

(function() {
    'use strict';

    // 欺骗页面焦点
    try {
        Object.defineProperty(document, 'hasFocus', { value: () => true, writable: true });
        Object.defineProperty(document, 'visibilityState', { value: 'visible', writable: true });
    } catch (e) {}

    // 监听消息
    window.addEventListener('message', function(event) {
        if (event.source !== window) return;

        if (event.data && event.data.action === 'BRIDGE_TOGGLE_VIDEO') {
            executeToggle();
        }
    });

    function executeToggle() {
        // 1. 用户验证过的 UI 按钮选择器
        const selector = '.bpx-player-ctrl-play, .bpx-player-ctrl-pause, .squirtle-video-start, .bilibili-player-video-btn-start';
        const uiBtn = document.querySelector(selector);
        
        if (uiBtn) {
            uiBtn.click();
            return;
        }

        // 2. Aria Label
        const ariaBtn = document.querySelector('[aria-label="播放"], [aria-label="暂停"]');
        if (ariaBtn) {
            ariaBtn.click();
            return;
        }

        // 3. Video 标签
        const video = document.querySelector('video');
        if (video) {
            if (video.paused) video.play();
            else video.pause();
        }
    }

})();
