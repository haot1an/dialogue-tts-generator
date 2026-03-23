"""
Embedded audio player bar.
Hidden until at least one MP3 is generated.
Uses pygame.mixer for MP3 playback.
"""

import os
import threading
import customtkinter as ctk
from typing import List, Optional


class PlayerBar(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._files: List[str] = []
        self._current_idx: int = 0
        self._playing = False
        self._duration_ms: int = 0
        self._poll_id = None

        try:
            import pygame
            pygame.mixer.init()
            self._pygame_ok = True
        except Exception:
            self._pygame_ok = False

        self._build()

    def _build(self):
        self.grid_columnconfigure(3, weight=1)

        # File selector
        ctk.CTkLabel(self, text="🎵").grid(row=0, column=0, padx=(8, 4))
        self._file_var = ctk.StringVar()
        self._file_combo = ctk.CTkComboBox(
            self, variable=self._file_var, values=[], width=200,
            command=self._on_file_select,
        )
        self._file_combo.grid(row=0, column=1, padx=4)

        # Transport buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=0, column=2, padx=4)
        ctk.CTkButton(btn_frame, text="◀◀", width=36, height=28,
                      command=self._restart).pack(side="left", padx=2)
        self._play_btn = ctk.CTkButton(btn_frame, text="▶", width=36, height=28,
                                        command=self._toggle_play)
        self._play_btn.pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="▶▶", width=36, height=28,
                      command=self._next).pack(side="left", padx=2)

        # Progress slider
        self._pos_var = ctk.DoubleVar(value=0)
        self._pos_slider = ctk.CTkSlider(
            self, from_=0, to=100, variable=self._pos_var,
            command=self._on_seek,
        )
        self._pos_slider.grid(row=0, column=3, sticky="ew", padx=4)

        # Time label
        self._time_label = ctk.CTkLabel(self, text="00:00 / 00:00", width=100)
        self._time_label.grid(row=0, column=4, padx=(4, 8))

    # ── Public API ─────────────────────────────────────────────

    def set_files(self, paths: List[str]):
        self._files = [p for p in paths if os.path.isfile(p)]
        if not self._files:
            return
        names = [os.path.basename(p) for p in self._files]
        self._file_combo.configure(values=names)
        self._current_idx = 0
        self._file_var.set(names[0])
        self._load_file(self._files[0])

    def _on_file_select(self, name: str):
        for i, p in enumerate(self._files):
            if os.path.basename(p) == name:
                self._current_idx = i
                self._load_file(p)
                break

    def _load_file(self, path: str):
        self._stop()
        if not self._pygame_ok:
            return
        try:
            import pygame
            pygame.mixer.music.load(path)
            # Get duration via pydub (fast, uses ffmpeg)
            try:
                from pydub import AudioSegment
                seg = AudioSegment.from_mp3(path)
                self._duration_ms = len(seg)
            except Exception:
                self._duration_ms = 0
            self._pos_var.set(0)
            self._update_time_label(0)
        except Exception as e:
            pass

    # ── Playback ───────────────────────────────────────────────

    def _toggle_play(self):
        if not self._pygame_ok or not self._files:
            return
        import pygame
        if self._playing:
            pygame.mixer.music.pause()
            self._playing = False
            self._play_btn.configure(text="▶")
            if self._poll_id:
                self.after_cancel(self._poll_id)
        else:
            if pygame.mixer.music.get_pos() == -1:
                pygame.mixer.music.play()
            else:
                pygame.mixer.music.unpause()
            self._playing = True
            self._play_btn.configure(text="⏸")
            self._poll()

    def _stop(self):
        if not self._pygame_ok:
            return
        import pygame
        pygame.mixer.music.stop()
        self._playing = False
        self._play_btn.configure(text="▶")
        if self._poll_id:
            self.after_cancel(self._poll_id)
            self._poll_id = None
        self._pos_var.set(0)
        self._update_time_label(0)

    def _restart(self):
        if not self._pygame_ok or not self._files:
            return
        import pygame
        pygame.mixer.music.rewind()
        if not self._playing:
            pygame.mixer.music.play()
            self._playing = True
            self._play_btn.configure(text="⏸")
            self._poll()

    def _next(self):
        if not self._files:
            return
        self._stop()
        self._current_idx = (self._current_idx + 1) % len(self._files)
        path = self._files[self._current_idx]
        self._file_var.set(os.path.basename(path))
        self._load_file(path)

    def _on_seek(self, value):
        if not self._pygame_ok or self._duration_ms == 0:
            return
        import pygame
        ms = float(value) / 100 * self._duration_ms
        pygame.mixer.music.set_pos(ms / 1000)

    def _poll(self):
        """Update position slider every 500ms."""
        if not self._pygame_ok:
            return
        import pygame
        if not pygame.mixer.music.get_busy():
            self._playing = False
            self._play_btn.configure(text="▶")
            self._pos_var.set(0)
            self._update_time_label(0)
            return
        pos_ms = pygame.mixer.music.get_pos()
        if self._duration_ms > 0:
            pct = min(100, pos_ms / self._duration_ms * 100)
            self._pos_var.set(pct)
        self._update_time_label(pos_ms)
        self._poll_id = self.after(500, self._poll)

    def _update_time_label(self, pos_ms: int):
        def fmt(ms):
            s = ms // 1000
            return f"{s//60:02d}:{s%60:02d}"
        self._time_label.configure(
            text=f"{fmt(pos_ms)} / {fmt(self._duration_ms)}"
        )
