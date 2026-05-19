import tkinter as tk
import winsound

# === Constants ===
WORK_MIN = 25
BREAK_MIN = 5
WORK_TIME = WORK_MIN * 60
BREAK_TIME = BREAK_MIN * 60

COLOR_WORK = '#e74c3c'
COLOR_BREAK = '#2ecc71'
COLOR_BG = '#f8f9fa'
COLOR_TEXT = '#2c3e50'
COLOR_RING_BG = '#e9ecef'
COLOR_GRAY = '#6c757d'
COLOR_LIGHT_GRAY = '#adb5bd'


class PomodoroTimer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('番茄钟')
        self.root.geometry('320x440+480+200')
        self.root.configure(bg=COLOR_BG)
        self.root.resizable(False, False)

        # state
        self.running = False
        self.is_break = False
        self.remaining = WORK_TIME
        self.total = WORK_TIME
        self.sessions_completed = 0
        self.timer_id = None

        self._setup_ui()
        self._update_display()
        self.root.mainloop()

    # ── UI ──────────────────────────────────────────────────────

    def _setup_ui(self):
        # session counter
        self.session_label = tk.Label(
            self.root, text='', font=('Microsoft YaHei', 11),
            bg=COLOR_BG, fg=COLOR_GRAY)
        self.session_label.pack(pady=(25, 5))

        # canvas – ring + time
        self.canvas = tk.Canvas(
            self.root, width=220, height=220,
            bg=COLOR_BG, highlightthickness=0)
        self.canvas.pack(pady=10)

        m = 12
        self.canvas.create_oval(
            m, m, 220 - m, 220 - m,
            outline=COLOR_RING_BG, width=9)

        self.progress = self.canvas.create_arc(
            m, m, 220 - m, 220 - m,
            start=-90, extent=0, style='arc',
            outline=COLOR_WORK, width=9)

        self.time_text = self.canvas.create_text(
            110, 95, text='25:00',
            font=('Microsoft YaHei', 42, 'bold'), fill=COLOR_TEXT)

        self.status_text = self.canvas.create_text(
            110, 135, text='工作中',
            font=('Microsoft YaHei', 13), fill=COLOR_WORK)

        # buttons
        btn_frame = tk.Frame(self.root, bg=COLOR_BG)
        btn_frame.pack(pady=10)

        self.start_btn = tk.Button(
            btn_frame, text='开始', command=self._toggle,
            font=('Microsoft YaHei', 12), width=8, bd=0,
            bg=COLOR_WORK, fg='white', cursor='hand2',
            activebackground='#c0392b', activeforeground='white')
        self.start_btn.pack(side=tk.LEFT, padx=6)

        self.reset_btn = tk.Button(
            btn_frame, text='重置', command=self._reset,
            font=('Microsoft YaHei', 12), width=8, bd=0,
            bg=COLOR_GRAY, fg='white', cursor='hand2',
            activebackground='#5a6268', activeforeground='white')
        self.reset_btn.pack(side=tk.LEFT, padx=6)

        self.skip_btn = tk.Button(
            btn_frame, text='跳过', command=self._skip,
            font=('Microsoft YaHei', 12), width=8, bd=0,
            bg='#17a2b8', fg='white', cursor='hand2',
            activebackground='#138496', activeforeground='white')
        self.skip_btn.pack(side=tk.LEFT, padx=6)

        # hint
        self.info_label = tk.Label(
            self.root, text='', font=('Microsoft YaHei', 10),
            bg=COLOR_BG, fg=COLOR_LIGHT_GRAY)
        self.info_label.pack(pady=(5, 20))

    # ── control ─────────────────────────────────────────────────

    def _toggle(self):
        if self.running:
            self._pause()
        else:
            self._start()

    def _start(self):
        self.running = True
        self.start_btn.config(text='暂停')
        self._countdown()

    def _pause(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.start_btn.config(text='继续')

    def _reset(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.is_break = False
        self.remaining = WORK_TIME
        self.total = WORK_TIME
        self.start_btn.config(text='开始')
        self._update_display()

    def _skip(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self._timer_complete()

    # ── timer ───────────────────────────────────────────────────

    def _countdown(self):
        if not self.running:
            return
        self.remaining -= 1
        self._update_display()

        if self.remaining <= 0:
            self._timer_complete()
            return

        self.timer_id = self.root.after(1000, self._countdown)

    def _timer_complete(self):
        self.running = False
        self.start_btn.config(text='开始')

        # beep three times
        for _ in range(3):
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)

        if not self.is_break:
            self.sessions_completed += 1
            self.is_break = True
            self.remaining = BREAK_TIME
            self.total = BREAK_TIME
        else:
            self.is_break = False
            self.remaining = WORK_TIME
            self.total = WORK_TIME

        self._update_display()

        # popup notification
        if self.is_break:
            title, msg = '专注完成！', '休息一会儿吧。'
        else:
            title, msg = '休息结束！', '开始下一个番茄吧。'
        self._show_notification(title, msg)

    def _show_notification(self, title, msg):
        top = tk.Toplevel(self.root)
        top.title(title)
        top.geometry('260x120+540+300')
        top.configure(bg=COLOR_BG)
        top.resizable(False, False)
        top.transient(self.root)
        top.grab_set()

        tk.Label(top, text=title, font=('Microsoft YaHei', 15, 'bold'),
                 bg=COLOR_BG, fg=COLOR_TEXT).pack(pady=(20, 5))
        tk.Label(top, text=msg, font=('Microsoft YaHei', 11),
                 bg=COLOR_BG, fg=COLOR_GRAY).pack()
        tk.Button(top, text='确定', command=top.destroy,
                  font=('Microsoft YaHei', 11), width=6, bd=0,
                  bg=COLOR_WORK, fg='white', cursor='hand2',
                  activebackground='#c0392b', activeforeground='white'
                  ).pack(pady=10)

    # ── display ─────────────────────────────────────────────────

    def _update_display(self):
        mins, secs = divmod(self.remaining, 60)
        self.canvas.itemconfig(self.time_text, text=f'{mins:02d}:{secs:02d}')

        color = COLOR_BREAK if self.is_break else COLOR_WORK
        status = '休息中' if self.is_break else '工作中'

        self.canvas.itemconfig(self.status_text, text=status, fill=color)
        self.canvas.itemconfig(self.progress, outline=color)

        progress = 1 - (self.remaining / self.total)
        self.canvas.itemconfig(self.progress, extent=-360 * progress)

        self.session_label.config(
            text=f'已完成 {self.sessions_completed} 个番茄' if self.sessions_completed else ''
        )

        self.info_label.config(
            text=f'番茄 {self.sessions_completed + 1}  ·  '
                 f'{"休息" if self.is_break else "专注"} {WORK_MIN} 分钟'
        )

        btn_color = COLOR_BREAK if self.is_break else COLOR_WORK
        self.start_btn.config(bg=btn_color, activebackground=btn_color)


if __name__ == '__main__':
    PomodoroTimer()
