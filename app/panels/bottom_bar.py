"""
Bottom bar:
  [Generate MP3]  [■ Stop]  [progress bar]  status label
  Log textbox (scrollable, read-only)
"""

import customtkinter as ctk
from typing import Callable, Optional


class BottomBar(ctk.CTkFrame):
    def __init__(self, master, on_generate: Callable, on_stop: Callable, **kwargs):
        super().__init__(master, **kwargs)
        self._on_generate = on_generate
        self._on_stop = on_stop
        self._build()

    def _build(self):
        self.grid_columnconfigure(2, weight=1)

        # ── Buttons ────────────────────────────────────────────
        self._gen_btn = ctk.CTkButton(
            self, text="Generate MP3", width=140, height=36,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_generate,
        )
        self._gen_btn.grid(row=0, column=0, padx=(8, 4), pady=6)

        self._stop_btn = ctk.CTkButton(
            self, text="■ Stop", width=80, height=36,
            fg_color="gray40", hover_color="gray30",
            state="disabled",
            command=self._on_stop,
        )
        self._stop_btn.grid(row=0, column=1, padx=4, pady=6)

        # ── Progress bar ───────────────────────────────────────
        self._progress = ctk.CTkProgressBar(self, height=16)
        self._progress.set(0)
        self._progress.grid(row=0, column=2, sticky="ew", padx=8)
        self._progress.grid_remove()   # hidden initially

        # ── Status label ──────────────────────────────────────
        self._status_var = ctk.StringVar(value="Ready")
        ctk.CTkLabel(self, textvariable=self._status_var,
                     anchor="w").grid(row=0, column=3, padx=(0, 8), sticky="ew")

        # ── Log box ────────────────────────────────────────────
        self._log = ctk.CTkTextbox(self, height=100, wrap="word",
                                    font=ctk.CTkFont(size=11, family="Courier"))
        self._log.configure(state="disabled")
        self._log.grid(row=1, column=0, columnspan=4, sticky="ew",
                       padx=8, pady=(0, 6))

    # ── Public API ─────────────────────────────────────────────

    def set_generating(self, active: bool):
        if active:
            self._gen_btn.configure(state="disabled", text="Generating…")
            self._stop_btn.configure(state="normal")
            self._progress.grid()
            self._progress.configure(mode="indeterminate")
            self._progress.start()
        else:
            self._gen_btn.configure(state="normal", text="Generate MP3")
            self._stop_btn.configure(state="disabled")
            self._progress.stop()
            self._progress.configure(mode="determinate")
            self._progress.set(0)

    def set_progress(self, current: int, total: int, status: str = ""):
        if total > 0:
            self._progress.configure(mode="determinate")
            self._progress.stop()
            self._progress.set(current / total)
        self._status_var.set(status or f"Line {current}/{total}")

    def set_status(self, text: str):
        self._status_var.set(text)

    def log(self, message: str):
        self._log.configure(state="normal")
        self._log.insert("end", message + "\n")
        self._log.see("end")
        self._log.configure(state="disabled")

    def clear_log(self):
        self._log.configure(state="normal")
        self._log.delete("1.0", "end")
        self._log.configure(state="disabled")
