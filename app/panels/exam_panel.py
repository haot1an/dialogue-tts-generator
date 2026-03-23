"""
Exam/Classroom options panel (right column):
  - Section announcement toggle
  - Repeat count
  - Repeat pause
  - Section pause
  - Merge audio toggle
  - Volume normalization target dBFS
"""

import customtkinter as ctk
from app.utils import config as cfg


class ExamPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._build()

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        row = 0

        ctk.CTkLabel(self, text="Exam / Teaching Options",
                     font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=row, column=0, columnspan=2, sticky="w", padx=8, pady=(8, 4))
        row += 1

        # ── Section announcement ───────────────────────────────
        self._ann_var = ctk.BooleanVar(value=cfg.get("section_announcement", True))
        ctk.CTkCheckBox(
            self, text='Section announcement  ("Section 1. Section 1.")',
            variable=self._ann_var,
            command=lambda: cfg.set_value("section_announcement", self._ann_var.get()),
        ).grid(row=row, column=0, columnspan=2, sticky="w", padx=8, pady=2)
        row += 1

        # ── Repeat count ───────────────────────────────────────
        ctk.CTkLabel(self, text="Play each section:").grid(
            row=row, column=0, sticky="w", padx=8, pady=2)
        self._repeat_var = ctk.StringVar(
            value=str(cfg.get("repeat_count", 2))
        )
        ctk.CTkComboBox(
            self, values=["1", "2", "3", "4", "5"],
            variable=self._repeat_var, width=60, height=28,
            command=lambda v: cfg.set_value("repeat_count", int(v)),
        ).grid(row=row, column=1, sticky="w", padx=4)
        ctk.CTkLabel(self, text="times").grid(row=row, column=1, sticky="e", padx=8)
        row += 1

        # ── Pause between repeats ──────────────────────────────
        ctk.CTkLabel(self, text="Pause between repeats:").grid(
            row=row, column=0, sticky="w", padx=8, pady=2)
        self._rep_pause_var = ctk.StringVar(
            value=str(cfg.get("repeat_pause_s", 5))
        )
        ctk.CTkComboBox(
            self, values=["0", "3", "5", "8", "10", "15", "20", "30"],
            variable=self._rep_pause_var, width=60, height=28,
            command=lambda v: cfg.set_value("repeat_pause_s", int(v)),
        ).grid(row=row, column=1, sticky="w", padx=4)
        ctk.CTkLabel(self, text="seconds").grid(row=row, column=1, sticky="e", padx=8)
        row += 1

        # ── Pause between sections ────────────────────────────
        ctk.CTkLabel(self, text="Pause between sections:").grid(
            row=row, column=0, sticky="w", padx=8, pady=2)
        self._sec_pause_var = ctk.StringVar(
            value=str(cfg.get("section_pause_s", 10))
        )
        ctk.CTkComboBox(
            self, values=["0", "5", "10", "15", "20", "30", "45", "60"],
            variable=self._sec_pause_var, width=60, height=28,
            command=lambda v: cfg.set_value("section_pause_s", int(v)),
        ).grid(row=row, column=1, sticky="w", padx=4)
        ctk.CTkLabel(self, text="seconds").grid(row=row, column=1, sticky="e", padx=8)
        row += 1

        # Separator
        ctk.CTkFrame(self, height=1, fg_color="gray50").grid(
            row=row, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        row += 1

        # ── Merge audio ────────────────────────────────────────
        self._merge_var = ctk.BooleanVar(value=cfg.get("merge_audio", False))
        ctk.CTkCheckBox(
            self, text="Merge all sections into one file  (_full.mp3)",
            variable=self._merge_var,
            command=lambda: cfg.set_value("merge_audio", self._merge_var.get()),
        ).grid(row=row, column=0, columnspan=2, sticky="w", padx=8, pady=2)
        row += 1

        # ── Volume normalisation ───────────────────────────────
        ctk.CTkLabel(self, text="Volume normalize to:").grid(
            row=row, column=0, sticky="w", padx=8, pady=2)
        self._norm_var = ctk.StringVar(
            value=str(cfg.get("normalize_dbfs", -3.0))
        )
        ctk.CTkComboBox(
            self, values=["-1.0", "-3.0", "-6.0", "-9.0", "-12.0"],
            variable=self._norm_var, width=70, height=28,
            command=lambda v: cfg.set_value("normalize_dbfs", float(v)),
        ).grid(row=row, column=1, sticky="w", padx=4)
        ctk.CTkLabel(self, text="dBFS").grid(row=row, column=1, sticky="e", padx=8)

    # ── Public getters ─────────────────────────────────────────

    @property
    def section_announcement(self) -> bool:
        return self._ann_var.get()

    @property
    def repeat_count(self) -> int:
        try:
            return int(self._repeat_var.get())
        except ValueError:
            return 1

    @property
    def repeat_pause_ms(self) -> int:
        try:
            return int(self._rep_pause_var.get()) * 1000
        except ValueError:
            return 0

    @property
    def section_pause_ms(self) -> int:
        try:
            return int(self._sec_pause_var.get()) * 1000
        except ValueError:
            return 0

    @property
    def merge_audio(self) -> bool:
        return self._merge_var.get()

    @property
    def normalize_dbfs(self) -> float:
        try:
            return float(self._norm_var.get())
        except ValueError:
            return -3.0
