"""THE LAST WORD: stop typing for 5 seconds and your writing disappears."""

import math
import time
import tkinter as tk
from tkinter import messagebox

BG, PANEL, TEXT, MUTED = "#17191D", "#292C33", "#F4F4F5", "#A1A1AA"
ACCENT, WARNING, DANGER = "#007AFF", "#F59E0B", "#EF4444"
FONT = "Segoe UI"
TIMEOUT_SECONDS = 5.0
WARNING_SECONDS = 2.0
TICK_MS = 100


class LastWordApp:
    def __init__(self, root):
        self.root = root
        self.timeout_seconds = TIMEOUT_SECONDS
        self.timer_id = None
        self.timer_running = False
        self.last_keystroke_time = 0.0
        self.generation = 0          # makes old callbacks harmless
        self._programmatic = False   # True while the app itself edits the text
        self.setup_ui()
        self.show_waiting()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def setup_ui(self):
        self.root.title("THE LAST WORD")
        self.root.configure(bg=BG)
        self.root.geometry("900x650")
        self.root.minsize(640, 480)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)

        def label(parent, text="", size=10, color=MUTED, bg=BG, weight="normal"):
            return tk.Label(parent, text=text, bg=bg, fg=color,
                            font=(FONT, size, weight))

        header = tk.Frame(self.root, bg=BG)
        header.grid(row=0, column=0, sticky="ew", padx=32, pady=(24, 12))
        label(header, "THE LAST WORD", 20, TEXT, weight="bold").pack(side="left")
        tk.Button(header, text="NEW SESSION", command=self.start_new_session,
                  bg=ACCENT, fg="white", activebackground="#0062CC",
                  activeforeground="white", relief="flat", bd=0, padx=18,
                  pady=8, cursor="hand2", takefocus=True,
                  font=(FONT, 10, "bold")).pack(side="right")

        timer = tk.Frame(self.root, bg=PANEL, padx=20, pady=12)
        timer.grid(row=1, column=0, sticky="ew", padx=32)
        self.countdown_label = label(timer, size=30, color=TEXT, bg=PANEL, weight="bold")
        self.countdown_label.pack(side="left")
        self.status_label = label(timer, bg=PANEL, weight="bold")
        self.status_label.pack(side="right")
        self.bar = tk.Canvas(timer, height=8, bg=BG, highlightthickness=0)
        self.bar.pack(side="left", fill="x", expand=True, padx=24)
        self.bar_fill = self.bar.create_rectangle(0, 0, 0, 8, width=0, fill=ACCENT)
        self.bar_fraction = 1.0
        self.bar.bind("<Configure>", lambda _e: self.draw_bar())

        area = tk.Frame(self.root, bg=PANEL, padx=4, pady=4)
        area.grid(row=2, column=0, sticky="nsew", padx=32, pady=16)
        area.columnconfigure(0, weight=1)
        area.rowconfigure(0, weight=1)
        # undo stays off so vanished writing cannot be brought back
        self.text = tk.Text(area, wrap="word", undo=False, bg=PANEL, fg=TEXT,
                            insertbackground=TEXT, selectbackground=ACCENT,
                            relief="flat", bd=0, highlightthickness=0,
                            padx=24, pady=20, spacing3=6, width=1, height=1,
                            font=(FONT, 15))
        self.text.grid(row=0, column=0, sticky="nsew")
        scroll = tk.Scrollbar(area, command=self.text.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.text.configure(yscrollcommand=scroll.set)
        self.placeholder = label(self.text, "Start writing.\nPause for 5 seconds and it all disappears.",
                                 14, bg=PANEL)
        self.placeholder.bind("<Button-1>", lambda _e: self.text.focus_set())
        # <<Modified>> fires for typing, Backspace, Delete, paste and cut,
        # but not for arrow keys, clicks or window resizing.
        self.text.bind("<<Modified>>", self.on_text_modified)
        self.text.focus_set()

        self.stats_label = label(self.root)
        self.stats_label.grid(row=3, column=0, sticky="w", padx=32, pady=(0, 16))

    def content(self):
        return self.text.get("1.0", "end-1c")

    def on_text_modified(self, _event=None):
        if not self.text.edit_modified():
            return
        self.text.edit_modified(False)  # re-arm the event
        if self._programmatic:
            return
        self.update_stats()
        if self.content().strip():
            self.reset_timer()
        else:
            self.cancel_timer()
            self.show_waiting()

    def reset_timer(self):
        self.cancel_timer()
        self.last_keystroke_time = time.monotonic()
        self.timer_running = True
        self.update_countdown(self.generation)

    def cancel_timer(self):
        self.generation += 1
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.timer_running = False

    def update_countdown(self, generation):
        if generation != self.generation or not self.timer_running:
            return  # stale callback
        if self.timer_id is not None:  # never leave a second loop scheduled
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        elapsed = time.monotonic() - self.last_keystroke_time
        remaining = self.timeout_seconds - elapsed
        if remaining <= 0:
            self.cancel_timer()
            self.clear_text()
            self.show_state(0, "TIME'S UP: your writing disappeared", DANGER)
            return
        if remaining <= WARNING_SECONDS:
            self.show_state(remaining, "KEEP TYPING!", WARNING)
        else:
            self.show_state(remaining, "WRITING", ACCENT)
        self.timer_id = self.root.after(TICK_MS, self.update_countdown, generation)

    def show_state(self, remaining, status, color):
        self.countdown_label.configure(text=f"{math.ceil(remaining)}s",
                                       fg=color if color != ACCENT else TEXT)
        self.status_label.configure(text=status, fg=color)
        self.bar_fraction = remaining / self.timeout_seconds
        self.bar.itemconfigure(self.bar_fill, fill=color)
        self.draw_bar()

    def show_waiting(self):
        self.show_state(self.timeout_seconds, "WAITING", ACCENT)
        self.update_stats()

    def draw_bar(self):
        self.bar.coords(self.bar_fill, 0, 0, self.bar.winfo_width() * self.bar_fraction, 8)

    def clear_text(self):
        self._programmatic = True
        self.text.delete("1.0", "end")
        self.text.edit_modified(False)
        self._programmatic = False
        self.update_stats()

    def update_stats(self):
        content = self.content()
        self.stats_label.configure(
            text=f"Words: {len(content.split())}    Characters: {len(content)}")
        if content:
            self.placeholder.place_forget()
        else:
            self.placeholder.place(relx=0.5, rely=0.4, anchor="center")

    def start_new_session(self):
        if self.content():
            # Pause while asking, so the text cannot vanish behind the dialog.
            was_running = self.timer_running
            elapsed = time.monotonic() - self.last_keystroke_time
            self.cancel_timer()
            if not messagebox.askyesno("New session", "Erase your current writing?",
                                       parent=self.root):
                if was_running:
                    self.last_keystroke_time = time.monotonic() - elapsed
                    self.timer_running = True
                    self.update_countdown(self.generation)
                self.text.focus_set()
                return
        self.cancel_timer()
        self.clear_text()
        self.show_waiting()
        self.text.focus_set()

    def close(self):
        self.cancel_timer()
        self.root.destroy()


def main():
    root = tk.Tk()
    LastWordApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
