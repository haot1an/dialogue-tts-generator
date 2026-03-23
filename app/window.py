"""
Main application window.
Assembles all panels and wires up inter-panel communication.
"""

import os
import asyncio
import threading
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from typing import Optional

from app.core import parser as p
from app.core.generator import build_all, GenerationResult
from app.utils.threading_helpers import WorkerThread
from app.utils import config as cfg
from app.panels.text_panel import TextPanel
from app.panels.voice_panel import VoicePanel
from app.panels.exam_panel import ExamPanel
from app.panels.bottom_bar import BottomBar
from app.panels.player_bar import PlayerBar


class MainWindow(ctk.CTk):
    def __init__(self, ffmpeg_path: str, ding_path: Optional[str] = None):
        super().__init__()
        self._ffmpeg_path = ffmpeg_path
        self._ding_path = ding_path
        self._sections = []
        self._worker: Optional[WorkerThread] = None
        self._network_ok: Optional[bool] = None

        ctk.set_appearance_mode(cfg.get("theme", "dark"))
        ctk.set_default_color_theme("blue")

        self.title("Dialogue TTS Generator")
        self.geometry("1100x780")
        self.minsize(900, 650)

        self._build()
        self._start_network_check()

    # ── Layout ─────────────────────────────────────────────────

    def _build(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=0)

        # ── Top bar ────────────────────────────────────────────
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, columnspan=3, sticky="ew", padx=8, pady=(6, 0))
        ctk.CTkLabel(top, text="Dialogue TTS Generator",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")

        self._net_label = ctk.CTkLabel(top, text="  🌐 Checking…", text_color="gray")
        self._net_label.pack(side="left", padx=16)

        ctk.CTkButton(
            top, text="☀ Light", width=72, height=26,
            command=lambda: self._set_theme("light")
        ).pack(side="right", padx=2)
        ctk.CTkButton(
            top, text="🌙 Dark", width=72, height=26,
            command=lambda: self._set_theme("dark")
        ).pack(side="right", padx=2)

        # ── Three-column content ───────────────────────────────
        self._text_panel = TextPanel(
            self,
            on_text_change=self._on_text_change,
            on_rate_change=lambda _: None,
            width=360,
        )
        self._text_panel.grid(row=2, column=0, sticky="nsew", padx=(8, 4), pady=4)
        self.grid_columnconfigure(0, weight=3)

        self._voice_panel = VoicePanel(self, width=320)
        self._voice_panel.grid(row=2, column=1, sticky="nsew", padx=4, pady=4)
        self.grid_columnconfigure(1, weight=2)

        self._exam_panel = ExamPanel(self, width=280)
        self._exam_panel.grid(row=2, column=2, sticky="nsew", padx=(4, 8), pady=4)
        self.grid_columnconfigure(2, weight=2)

        # ── Bottom bar ─────────────────────────────────────────
        self._bottom = BottomBar(
            self,
            on_generate=self._on_generate,
            on_stop=self._on_stop,
        )
        self._bottom.grid(row=3, column=0, columnspan=3, sticky="ew", padx=0, pady=0)

        # ── Player bar (hidden until files ready) ──────────────
        self._player = PlayerBar(self)
        # Not shown yet; shown after first successful generation

    # ── Text change callback ───────────────────────────────────

    def _on_text_change(self, text: str):
        self._sections = p.parse(text)
        self._voice_panel.update_characters(self._sections)

    # ── Generate / Stop ────────────────────────────────────────

    def _on_generate(self):
        if not self._sections or not any(s.lines for s in self._sections):
            messagebox.showwarning("No Content", "Please enter or import dialogue text first.")
            return

        rate_str = self._text_panel.get_rate_str()
        voice_map = self._voice_panel.assignments
        silence_ms = self._voice_panel.silence_ms
        output_dir = self._voice_panel.output_dir
        base_name = self._voice_panel.base_name
        exam = self._exam_panel

        if not os.path.isdir(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Output Error", f"Cannot create output folder:\n{e}")
                return

        self._bottom.set_generating(True)
        self._bottom.clear_log()
        self._bottom.set_status("Starting…")

        sections = list(self._sections)

        def coro_factory():
            return build_all(
                sections=sections,
                voice_map=voice_map,
                rate=rate_str,
                silence_ms=silence_ms,
                output_dir=output_dir,
                base_name=base_name,
                stop_event=self._worker.stop_event,
                progress_cb=self._on_progress,
                log_cb=self._on_log,
                target_dbfs=exam.normalize_dbfs,
                section_announcement=exam.section_announcement,
                repeat_count=exam.repeat_count,
                repeat_pause_ms=exam.repeat_pause_ms,
                section_pause_ms=exam.section_pause_ms,
                merge_audio=exam.merge_audio,
                ding_path=self._ding_path,
            )

        self._worker = WorkerThread(
            coro_factory=coro_factory,
            on_done=self._on_done,
            root=self,
            on_log=self._bottom.log,
        )
        self._worker.start()

    def _on_stop(self):
        if self._worker:
            self._worker.stop()
            self._bottom.set_status("Stopping…")

    # ── Callbacks (called on main thread via root.after) ───────

    def _on_progress(self, current: int, total: int, char: str,
                     preview: str, section_idx: int):
        self._bottom.set_progress(
            current, total,
            f"Section {section_idx}  •  [{current}/{total}] {char}: {preview}"
        )

    def _on_log(self, msg: str):
        self._bottom.log(msg)

    def _on_done(self, result):
        self._bottom.set_generating(False)
        if isinstance(result, Exception):
            messagebox.showerror("Generation Error", str(result))
            self._bottom.set_status(f"Error: {result}")
            return

        if result.cancelled:
            self._bottom.set_status("Stopped by user. Partial output may exist.")
            return

        if result.success and result.output_paths:
            names = [os.path.basename(p) for p in result.output_paths]
            self._bottom.set_status(f"Done ✓  →  {', '.join(names)}")
            # Show / update player
            self._show_player(result.output_paths)
        else:
            self._bottom.set_status("Finished (no output).")

    def _show_player(self, paths):
        if not self._player.winfo_ismapped():
            self._player.grid(row=4, column=0, columnspan=3, sticky="ew",
                              padx=8, pady=(0, 4))
        self._player.set_files(paths)

    # ── Network check ──────────────────────────────────────────

    def _start_network_check(self):
        def _check():
            ok = False
            try:
                import urllib.request
                urllib.request.urlopen(
                    "https://speech.platform.bing.com", timeout=3
                )
                ok = True
            except Exception:
                pass
            self.after(0, lambda: self._update_net_status(ok))
            self.after(60_000, self._start_network_check)

        t = threading.Thread(target=_check, daemon=True)
        t.start()

    def _update_net_status(self, ok: bool):
        self._network_ok = ok
        if ok:
            self._net_label.configure(text="  🌐 Connected", text_color="green")
        else:
            self._net_label.configure(
                text="  ⚠ No network — TTS will fail",
                text_color="red"
            )

    # ── Theme ──────────────────────────────────────────────────

    def _set_theme(self, mode: str):
        ctk.set_appearance_mode(mode)
        cfg.set_value("theme", mode)
