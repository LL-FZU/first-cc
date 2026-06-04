"""
番茄钟 - 简洁桌面番茄工作法计时器
功能：25分钟工作 / 5分钟休息，开始/暂停/重置，系统通知提醒
"""

import tkinter as tk
from tkinter import messagebox
import winsound
import threading


# ── 常量 ──────────────────────────────────────────────
WORK_MINUTES = 25      # 工作时长（分钟）
BREAK_MINUTES = 5      # 休息时长（分钟）

# 颜色主题
BG_COLOR = "#2C3E50"        # 深蓝灰背景
WORK_COLOR = "#E74C3C"      # 工作状态 - 红色
BREAK_COLOR = "#2ECC71"     # 休息状态 - 绿色
TEXT_COLOR = "#ECF0F1"      # 文字颜色
BTN_BG = "#34495E"          # 按钮背景
BTN_ACTIVE = "#4A6A8A"      # 按钮按下


class PomodoroApp:
    """番茄钟主应用"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🍅 番茄钟")
        self.root.geometry("320x400")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        # 状态变量
        self.is_running = False       # 计时器是否在运行
        self.is_paused = False        # 是否暂停
        self.is_work = True           # True=工作, False=休息
        self.remaining = WORK_MINUTES * 60  # 剩余秒数
        self.pomodoro_count = 0       # 完成的番茄数
        self.timer_id = None          # tkinter after 回调 ID

        self._build_ui()

    # ── 界面构建 ──────────────────────────────────────

    def _build_ui(self):
        """构建界面元素"""
        # 标题
        tk.Label(
            self.root, text="🍅 番茄钟", font=("Microsoft YaHei", 20, "bold"),
            bg=BG_COLOR, fg=TEXT_COLOR
        ).pack(pady=(20, 5))

        # 状态标签
        self.status_label = tk.Label(
            self.root, text="准备开始", font=("Microsoft YaHei", 12),
            bg=BG_COLOR, fg=TEXT_COLOR
        )
        self.status_label.pack(pady=5)

        # 倒计时显示
        self.time_label = tk.Label(
            self.root, text=self._format_time(self.remaining),
            font=("Consolas", 56, "bold"), bg=BG_COLOR, fg=WORK_COLOR
        )
        self.time_label.pack(pady=20)

        # 按钮区域
        btn_frame = tk.Frame(self.root, bg=BG_COLOR)
        btn_frame.pack(pady=10)

        self.start_btn = self._make_button(btn_frame, "开始", self._on_start)
        self.start_btn.pack(side=tk.LEFT, padx=8)

        self.pause_btn = self._make_button(btn_frame, "暂停", self._on_pause)
        self.pause_btn.pack(side=tk.LEFT, padx=8)
        self.pause_btn.config(state=tk.DISABLED)

        self.reset_btn = self._make_button(btn_frame, "重置", self._on_reset)
        self.reset_btn.pack(side=tk.LEFT, padx=8)

        # 番茄计数
        self.count_label = tk.Label(
            self.root, text="已完成: 0 个番茄 🍅",
            font=("Microsoft YaHei", 11), bg=BG_COLOR, fg=TEXT_COLOR
        )
        self.count_label.pack(pady=(20, 10))

    def _make_button(self, parent, text, command):
        """创建统一风格的按钮"""
        return tk.Button(
            parent, text=text, command=command,
            font=("Microsoft YaHei", 11), width=6, height=1,
            bg=BTN_BG, fg=TEXT_COLOR, activebackground=BTN_ACTIVE,
            activeforeground=TEXT_COLOR, relief=tk.FLAT, cursor="hand2"
        )

    # ── 按钮事件 ──────────────────────────────────────

    def _on_start(self):
        """点击开始"""
        if self.is_running and not self.is_paused:
            return  # 已经在运行，忽略

        if self.is_paused:
            # 从暂停恢复
            self.is_paused = False
        else:
            # 全新开始
            self.remaining = (WORK_MINUTES if self.is_work else BREAK_MINUTES) * 60

        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.status_label.config(text="工作中 🎯" if self.is_work else "休息中 ☕")
        self._tick()

    def _on_pause(self):
        """点击暂停"""
        if not self.is_running or self.is_paused:
            return
        self.is_paused = True
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED)
        self.status_label.config(text="已暂停 ⏸")

    def _on_reset(self):
        """点击重置"""
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.is_running = False
        self.is_paused = False
        self.is_work = True
        self.remaining = WORK_MINUTES * 60
        self._update_display()
        self.status_label.config(text="准备开始")
        self.time_label.config(fg=WORK_COLOR)
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED)

    # ── 计时核心 ──────────────────────────────────────

    def _tick(self):
        """每秒执行一次，更新倒计时"""
        if not self.is_running or self.is_paused:
            return

        self.remaining -= 1
        self._update_display()

        if self.remaining <= 0:
            self._on_timer_end()
        else:
            self.timer_id = self.root.after(1000, self._tick)

    def _on_timer_end(self):
        """计时结束处理"""
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED)

        # 播放提示音（新线程，避免阻塞 UI）
        threading.Thread(target=self._play_sound, daemon=True).start()

        if self.is_work:
            # 工作结束 → 计数+1，切换到休息
            self.pomodoro_count += 1
            self.count_label.config(text=f"已完成: {self.pomodoro_count} 个番茄 🍅")
            self.is_work = False
            self.remaining = BREAK_MINUTES * 60
            self._show_notification("工作结束！", "休息一下吧 ☕")
            self.status_label.config(text="准备休息")
        else:
            # 休息结束 → 切换回工作
            self.is_work = True
            self.remaining = WORK_MINUTES * 60
            self._show_notification("休息结束！", "开始下一个番茄吧 🍅")
            self.status_label.config(text="准备工作")

        self._update_display()
        self.time_label.config(fg=WORK_COLOR if self.is_work else BREAK_COLOR)

    # ── 辅助方法 ──────────────────────────────────────

    def _update_display(self):
        """更新倒计时显示"""
        self.time_label.config(text=self._format_time(self.remaining))

    @staticmethod
    def _format_time(seconds):
        """秒数格式化为 MM:SS"""
        m, s = divmod(seconds, 60)
        return f"{m:02d}:{s:02d}"

    @staticmethod
    def _play_sound():
        """播放提示音"""
        try:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception:
            pass

    @staticmethod
    def _show_notification(title, message):
        """弹出系统通知"""
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, message, f"🍅 {title}", 0x40)
        except Exception:
            messagebox.showinfo(title, message)

    # ── 启动 ──────────────────────────────────────────

    def run(self):
        """启动应用"""
        self.root.mainloop()


if __name__ == "__main__":
    app = PomodoroApp()
    app.run()
