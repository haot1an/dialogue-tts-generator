"""
Right panel — Voice Assignment + Output Settings + Silence Gap.

Dynamic character rows auto-update when text changes.
Supports: add / delete characters, template save/load, single-line preview.
"""

import asyncio
import os
import tempfile
import threading
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, simpledialog
from typing import Callable, Dict, List, Optional

from app.models.voices import VoiceAssignment, FEMALE_VOICES
from app.models.name_gender import guess_gender
from app.widgets.voice_row import VoiceRow
from app.utils import config as cfg
from app.utils import templates as tmpl


class VoicePanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        # character → VoiceAssignment
        self._assignments: Dict[str, VoiceAssignment] = {}
        self._rows: Dict[str, VoiceRow] = {}
        self._preview_thread: Optional[threading.Thread] = None
        self._preview_char: Optional[str] = None
        # source text (for preview first line)
        self._sections = []
        self._build()
        self._load_saved_assignments()

    # ── Build ──────────────────────────────────────────────────

    def _build(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 2))
        ctk.CTkLabel(hdr, text="Voice Assignment",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(side="left")

        # Template controls
        tmpl_frame = ctk.CTkFrame(self, fg_color="transparent")
        tmpl_frame.grid(row=1, column=0, sticky="ew", padx=8, pady=2)
        ctk.CTkLabel(tmpl_frame, text="Template:").pack(side="left")
        self._tmpl_var = ctk.StringVar(value=cfg.get("last_template", "Default"))
        self._tmpl_combo = ctk.CTkComboBox(
            tmpl_frame, variable=self._tmpl_var,
            values=tmpl.list_templates(), width=120, height=26
        )
        self._tmpl_combo.pack(side="left", padx=4)
        ctk.CTkButton(tmpl_frame, text="Load", width=52, height=26,
                      command=self._load_template).pack(side="left", padx=2)
        ctk.CTkButton(tmpl_frame, text="Save", width=52, height=26,
                      command=self._save_template).pack(side="left", padx=2)

        # Scrollable rows area
        self._scroll = ctk.CTkScrollableFrame(self, label_text="")
        self._scroll.grid(row=2, column=0, sticky="nsew", padx=8, pady=4)
        self.grid_rowconfigure(2, weight=1)

        # Add / Delete buttons
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.grid(row=3, column=0, sticky="ew", padx=8, pady=2)
        ctk.CTkButton(btn_row, text="+ Add Character", width=130, height=26,
                      command=self._add_character).pack(side="left", padx=(0, 4))
        ctk.CTkButton(btn_row, text="− Delete Selected", width=130, height=26,
                      fg_color="gray40", hover_color="gray30",
                      command=self._delete_selected).pack(side="left")

        # ── Output settings ────────────────────────────────────
        out_frame = ctk.CTkFrame(self, fg_color="transparent")
        out_frame.grid(row=4, column=0, sticky="ew", padx=8, pady=(8, 2))
        out_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(out_frame, text="Output",
                     font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, columnspan=3, sticky="w")
        ctk.CTkLabel(out_frame, text="Folder:").grid(row=1, column=0, sticky="w", pady=2)
        self._out_dir_var = ctk.StringVar(value=cfg.get("output_dir", str(os.path.expanduser("~"))))
        ctk.CTkEntry(out_frame, textvariable=self._out_dir_var,
                     height=26).grid(row=1, column=1, sticky="ew", padx=4)
        ctk.CTkButton(out_frame, text="Browse", width=60, height=26,
                      command=self._browse_output).grid(row=1, column=2)
        ctk.CTkLabel(out_frame, text="Base name:").grid(row=2, column=0, sticky="w", pady=2)
        self._base_name_var = ctk.StringVar(value=cfg.get("base_name", "dialogue"))
        ctk.CTkEntry(out_frame, textvariable=self._base_name_var,
                     height=26).grid(row=2, column=1, sticky="ew", padx=4)
        ctk.CTkLabel(out_frame, text=".mp3", width=32).grid(row=2, column=2)

        # Save output settings on change
        self._out_dir_var.trace_add("write", lambda *_: cfg.set_value("output_dir", self._out_dir_var.get()))
        self._base_name_var.trace_add("write", lambda *_: cfg.set_value("base_name", self._base_name_var.get()))

        # ── Silence gap ────────────────────────────────────────
        sil_frame = ctk.CTkFrame(self, fg_color="transparent")
        sil_frame.grid(row=5, column=0, sticky="ew", padx=8, pady=(4, 8))
        sil_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(sil_frame, text="Line gap:",
                     font=ctk.CTkFont(size=13)).grid(row=0, column=0, sticky="w")
        initial_ms = cfg.get("silence_ms", 500)
        self._silence_var = ctk.DoubleVar(value=initial_ms / 1000)
        self._sil_slider = ctk.CTkSlider(
            sil_frame, from_=0.1, to=2.0, number_of_steps=19,
            variable=self._silence_var,
            command=self._on_silence_change,
        )
        self._sil_slider.grid(row=0, column=1, sticky="ew", padx=4)
        self._sil_label = ctk.CTkLabel(sil_frame,
                                        text=f"{initial_ms/1000:.1f}s", width=40)
        self._sil_label.grid(row=0, column=2)

    # ── Row management ─────────────────────────────────────────

    def update_characters(self, sections):
        """Called when text changes. sections: List[DialogueSection]"""
        self._sections = sections
        from app.core.parser import all_characters
        chars = all_characters(sections)

        # Add new characters
        for ch in chars:
            if ch not in self._assignments:
                gender = guess_gender(ch)
                voice = FEMALE_VOICES[0] if gender == "Female" else \
                    __import__("app.models.voices", fromlist=["MALE_VOICES"]).MALE_VOICES[0]
                self._assignments[ch] = VoiceAssignment(
                    character=ch, gender=gender, voice=voice
                )
                self._add_row(ch)

        # Save to config
        self._persist_assignments()

    def _add_row(self, character: str):
        if character in self._rows:
            return
        row = VoiceRow(
            self._scroll,
            assignment=self._assignments[character],
            on_change=self._on_assignment_change,
            on_preview=self._on_preview,
        )
        row.pack(fill="x", pady=2)
        self._rows[character] = row

    def _add_character(self):
        name = simpledialog.askstring("Add Character", "Character name:")
        if name:
            name = name.strip()
            if name and name not in self._assignments:
                gender = guess_gender(name)
                from app.models.voices import MALE_VOICES
                voice = FEMALE_VOICES[0] if gender == "Female" else MALE_VOICES[0]
                self._assignments[name] = VoiceAssignment(
                    character=name, gender=gender, voice=voice
                )
                self._add_row(name)
                self._persist_assignments()

    def _delete_selected(self):
        to_delete = [ch for ch, row in self._rows.items() if row.selected]
        for ch in to_delete:
            self._rows[ch].destroy()
            del self._rows[ch]
            del self._assignments[ch]
        self._persist_assignments()

    def _on_assignment_change(self, assignment: VoiceAssignment):
        self._assignments[assignment.character] = assignment
        self._persist_assignments()

    # ── Preview ────────────────────────────────────────────────

    def _on_preview(self, assignment: VoiceAssignment):
        # Stop any existing preview
        if self._preview_char and self._preview_char in self._rows:
            self._rows[self._preview_char].set_preview_state(False)
        try:
            import pygame
            pygame.mixer.music.stop()
        except Exception:
            pass

        if self._preview_char == assignment.character:
            self._preview_char = None
            return

        self._preview_char = assignment.character
        if assignment.character in self._rows:
            self._rows[assignment.character].set_preview_state(True)

        # Find preview text
        preview_text = f"Hello, my name is {assignment.character}."
        for section in self._sections:
            for line in section.lines:
                if line.character == assignment.character:
                    preview_text = line.text
                    break

        rate_str = "+0%"
        # Try to get current rate from window
        try:
            rate_str = self.winfo_toplevel()._text_panel.get_rate_str()
        except Exception:
            pass

        def _do_preview():
            import asyncio
            import edge_tts

            async def _synth():
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                    out = f.name
                await edge_tts.Communicate(
                    preview_text, assignment.voice, rate=rate_str
                ).save(out)
                return out

            try:
                path = asyncio.run(_synth())
                import pygame
                pygame.mixer.init()
                pygame.mixer.music.load(path)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    import time
                    time.sleep(0.1)
            except Exception:
                pass
            finally:
                try:
                    os.unlink(path)
                except Exception:
                    pass
                self.after(0, lambda: self._preview_done(assignment.character))

        t = threading.Thread(target=_do_preview, daemon=True)
        t.start()

    def _preview_done(self, character: str):
        if character in self._rows:
            self._rows[character].set_preview_state(False)
        if self._preview_char == character:
            self._preview_char = None

    # ── Templates ──────────────────────────────────────────────

    def _load_template(self):
        name = self._tmpl_var.get()
        data = tmpl.load_template(name)
        if not data:
            return
        # Apply to existing characters; add generic entries for template chars
        for ch, info in data.items():
            if ch.startswith("_default"):
                continue
            if ch in self._assignments:
                self._assignments[ch] = VoiceAssignment.from_dict(ch, info)
                if ch in self._rows:
                    self._rows[ch].destroy()
                    del self._rows[ch]
                self._add_row(ch)
        cfg.set_value("last_template", name)
        self._refresh_tmpl_list()

    def _save_template(self):
        name = simpledialog.askstring(
            "Save Template", "Template name:", initialvalue=self._tmpl_var.get()
        )
        if name:
            data = {ch: va.to_dict() for ch, va in self._assignments.items()}
            tmpl.save_template(name, data)
            self._refresh_tmpl_list()
            self._tmpl_var.set(name)

    def _refresh_tmpl_list(self):
        names = tmpl.list_templates()
        self._tmpl_combo.configure(values=names)

    # ── Silence ────────────────────────────────────────────────

    def _on_silence_change(self, value):
        v = round(float(value), 1)
        self._sil_label.configure(text=f"{v:.1f}s")
        cfg.set_value("silence_ms", int(v * 1000))

    # ── Output ─────────────────────────────────────────────────

    def _browse_output(self):
        d = filedialog.askdirectory(title="Select Output Folder")
        if d:
            self._out_dir_var.set(d)

    # ── Persistence ────────────────────────────────────────────

    def _load_saved_assignments(self):
        saved = cfg.get("voice_assignments", {})
        for ch, info in saved.items():
            self._assignments[ch] = VoiceAssignment.from_dict(ch, info)
            self._add_row(ch)

    def _persist_assignments(self):
        cfg.set_value("voice_assignments",
                      {ch: va.to_dict() for ch, va in self._assignments.items()})

    # ── Public getters ─────────────────────────────────────────

    @property
    def assignments(self) -> Dict[str, VoiceAssignment]:
        return dict(self._assignments)

    @property
    def output_dir(self) -> str:
        return self._out_dir_var.get()

    @property
    def base_name(self) -> str:
        return self._base_name_var.get() or "dialogue"

    @property
    def silence_ms(self) -> int:
        return int(self._silence_var.get() * 1000)
