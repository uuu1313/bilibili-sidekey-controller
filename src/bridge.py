import asyncio
import threading
import tkinter as tk
from tkinter import ttk
import websockets
from pynput import mouse
import ctypes
import json
import sys

# Windows 消息常量
WM_XBUTTONDOWN = 0x020B
WM_XBUTTONUP = 0x020C
XBUTTON1 = 0x0001 # 侧键3 (Back)
XBUTTON2 = 0x0002 # 侧键4 (Forward)

class BridgeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("B站侧键助手")
        # 极简模式：小巧的长条形
        self.root.geometry("220x70")
        self.root.resizable(False, False)
        self.root.attributes('-topmost', True)
        
        # 现代暗色主题
        self.root.configure(bg="#2D2D2D")
        
        # 状态变量
        self.intercept_enabled = False 
        self.connected_clients = set()
        self.loop = None
        
        # 样式配置
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TLabel", background="#2D2D2D", foreground="#FFFFFF", font=("Segoe UI", 10))
        
        # 主布局
        main_frame = tk.Frame(root, bg="#2D2D2D")
        main_frame.pack(expand=True, fill="both", padx=15, pady=10)
        
        # 状态指示灯 (左侧)
        self.status_canvas = tk.Canvas(main_frame, width=16, height=16, bg="#2D2D2D", highlightthickness=0)
        self.status_canvas.pack(side="left", padx=(0, 10))
        self.status_circle = self.status_canvas.create_oval(2, 2, 14, 14, fill="#888888", outline="")
        
        # 文字信息 (右侧)
        info_frame = tk.Frame(main_frame, bg="#2D2D2D")
        info_frame.pack(side="left", fill="x")
        
        self.mode_label = tk.Label(info_frame, text="普通模式", bg="#2D2D2D", fg="#AAAAAA", font=("Segoe UI", 11, "bold"), anchor="w")
        self.mode_label.pack(fill="x")
        
        self.tip_label = tk.Label(info_frame, text="按 [侧键4] 切换", bg="#2D2D2D", fg="#666666", font=("Segoe UI", 8), anchor="w")
        self.tip_label.pack(fill="x")

        # 启动监听
        self.listener = mouse.Listener(win32_event_filter=self.win32_event_filter)
        self.listener.start()

        # 启动 WebSocket
        self.start_server()

        # 优雅退出
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def update_ui(self):
        if self.intercept_enabled:
            # 激活状态：绿色高亮
            self.status_canvas.itemconfig(self.status_circle, fill="#4CAF50") # Green
            self.mode_label.config(text="游戏模式 (已拦截)", fg="#4CAF50")
            self.tip_label.config(text="[侧键3] 控制视频")
        else:
            # 普通状态：灰色
            self.status_canvas.itemconfig(self.status_circle, fill="#888888") # Gray
            self.mode_label.config(text="普通模式", fg="#AAAAAA")
            self.tip_label.config(text="按 [侧键4] 开启")

    def toggle_mode(self):
        self.intercept_enabled = not self.intercept_enabled
        self.update_ui()
        # 窗口微微闪烁一下提示用户
        self.root.attributes('-alpha', 0.8)
        self.root.after(100, lambda: self.root.attributes('-alpha', 1.0))

    async def broadcast(self, message):
        if not self.connected_clients:
            return
        
        tasks = []
        msg_str = json.dumps(message)
        for ws in self.connected_clients:
            try:
                tasks.append(ws.send(msg_str))
            except:
                pass
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    def send_toggle_command(self):
        if self.loop:
            asyncio.run_coroutine_threadsafe(self.broadcast({"action": "toggle_video"}), self.loop)

    def win32_event_filter(self, msg, data):
        # 同时拦截按下(DOWN)和抬起(UP)事件，彻底防止浏览器获取该事件
        if msg != WM_XBUTTONDOWN and msg != WM_XBUTTONUP:
            return True
        
        xbutton_id = data.mouseData >> 16
        
        if xbutton_id == XBUTTON2: # 侧键4 (Forward) -> 切换模式
            # 仅在按下时触发逻辑，但两个事件都拦截
            if msg == WM_XBUTTONDOWN:
                self.root.after(0, self.toggle_mode)
            return False # 拦截，防止页面前进
            
        elif xbutton_id == XBUTTON1: # 侧键3 (Back) -> 视频控制
            if self.intercept_enabled:
                # 仅在按下时发送指令，但两个事件都拦截
                if msg == WM_XBUTTONDOWN:
                    self.send_toggle_command()
                return False # 拦截，防止后退
            else:
                return True # 放行

        return True

    # WebSocket Logic
    async def handler(self, websocket):
        self.connected_clients.add(websocket)
        try:
            await websocket.wait_closed()
        finally:
            self.connected_clients.remove(websocket)

    def start_server_thread(self):
        async def serve():
            async with websockets.serve(self.handler, "127.0.0.1", 19527):
                await asyncio.Future()

        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(serve())

    def start_server(self):
        t = threading.Thread(target=self.start_server_thread, daemon=True)
        t.start()

    def on_closing(self):
        if self.listener:
            self.listener.stop()
        self.root.destroy()
        import os
        os._exit(0)

if __name__ == "__main__":
    root = tk.Tk()
    app = BridgeApp(root)
    root.mainloop()
