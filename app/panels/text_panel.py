"""
Left panel:
  - Dialogue text editor (import / paste)
  - Speed preset buttons + fine-tune slider
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
from typing import Callable

from app.core.parser import clean_text
from app import utils

SPEED_PRESETS = {
    "Slow":   -20,
    "Normal":   0,
    "Fast":   +20,
    "Exam":   -10,
}


class TextPanel(ctk.CTkFrame):
    def __init__(self, master, on_text_change: Callable, on_rate_change: Callable, **kwargs):
        super().__init__(master, **kwargs)
        self._on_text_change = on_text_change
        self._on_rate_change = on_rate_change
        self._build()

    def _build(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ── Section title ──────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 2))
        ctk.CTkLabel(hdr, text="Dialogue Text",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")
        ctk.CTkButton(hdr, text="Import .txt", width=90, height=28,
                      command=self._import_file).pack(side="right", padx=(4, 0))
        ctk.CTkButton(hdr, text="Clear", width=60, height=28,
                      fg_color="gray40", hover_color="gray30",
                      command=self._clear).pack(side="right", padx=4)

        # ── Text editor ────────────────────────────────────────
        self._textbox = ctk.CTkTextbox(self, wrap="word", font=ctk.CTkFont(size=13))
        self._textbox.grid(row=1, column=0, sticky="nsew", padx=8, pady=4)
        self._textbox.bind("<<Modified>>", self._on_modified)
        # Also bind key events for live parsing
        self._textbox.bind("<KeyRelease>", self._on_key_release)

        # ── Speed section ──────────────────────────────────────
        spd_frame = ctk.CTkFrame(self, fg_color="transparent")
        spd_frame.grid(row=2, column=0, sticky="ew", padx=8, pady=(4, 2))
        ctk.CTkLabel(spd_frame, text="Speed",
                     font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, columnspan=4, sticky="w")

        self._preset_btns = {}
        for col, (label, val) in enumerate(SPEED_PRESETS.items()):
            btn = ctk.CTkButton(
                spd_frame, text=label, width=62, height=28,
                command=lambda v=val, l=label: self._apply_preset(l, v),
            )
            btn.grid(row=1, column=col, padx=(0, 4), pady=2)
            self._preset_btns[label] = btn

        # Fine-tune slider
        from app.utils import config as cfg
        initial_rate = cfg.get("rate", -10)

        slider_frame = ctk.CTkFrame(self, fg_color="transparent")
        slider_frame.grid(row=3, column=0, sticky="ew", padx=8, pady=(0, 4))
        slider_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(slider_frame, text="Fine-tune:").grid(row=0, column=0, padx=(0, 6))
        self._rate_var = ctk.IntVar(value=initial_rate)
        self._slider = ctk.CTkSlider(
            slider_frame, from_=-50, to=50, number_of_steps=100,
            variable=self._rate_var,
            command=self._on_slider,
        )
        self._slider.grid(row=0, column=1, sticky="ew", padx=4)
        self._rate_label = ctk.CTkLabel(slider_frame, text=self._fmt_rate(initial_rate),
                                         width=52)
        self._rate_label.grid(row=0, column=2, padx=(4, 0))

        # Highlight current preset
        self._highlight_matching_preset(initial_rate)

    # ── Callbacks ──────────────────────────────────────────────

    def _import_file(self):
        path = filedialog.askopenfilename(
            title="Import Dialogue Text",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path:
            with open(path, encoding="utf-8", errors="replace") as f:
                raw = f.read()
            cleaned = clean_text(raw)
            self._textbox.delete("1.0", "end")
            self._textbox.insert("1.0", cleaned)
            self._on_text_change(cleaned)

    def _clear(self):
        self._textbox.delete("1.0", "end")
        self._on_text_change("")

    def _on_modified(self, _event=None):
        self._textbox.edit_modified(False)

    def _on_key_release(self, _event=None):
        text = self._textbox.get("1.0", "end-1c")
        self._on_text_change(text)

    def _apply_preset(self, label: str, value: int):
        self._rate_var.set(value)
        self._rate_label.configure(text=self._fmt_rate(value))
        self._highlight_matching_preset(value)
        self._on_rate_change(value)
        from app.utils import config as cfg
        cfg.set_value("rate", value)

    def _on_slider(self, value):
        v = int(value)
        self._rate_var.set(v)
        self._rate_label.configure(text=self._fmt_rate(v))
        self._highlight_matching_preset(v)
        self._on_rate_change(v)
        from app.utils import config as cfg
        cfg.set_value("rate", v)

    def _highlight_matching_preset(self, value: int):
        for label, val in SPEED_PRESETS.items():
            btn = self._preset_btns[label]
            if val == value:
                btn.configure(fg_color=("gray30", "gray70"))
            else:
                btn.configure(fg_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"])

    @staticmethod
    def _fmt_rate(v: int) -> str:
        return f"+{v}%" if v >= 0 else f"{v}%"

    # ── Public API ─────────────────────────────────────────────

    def get_text(self) -> str:
        return self._textbox.get("1.0", "end-1c")

    def get_rate_str(self) -> str:
        return self._fmt_rate(self._rate_var.get())

    def set_text(self, text: str):
        self._textbox.delete("1.0", "end")
        self._textbox.insert("1.0", text)
