"""
One row in the voice assignment panel:
  [✓] CharName  [Female|Male]  [Voice▼]  [▶ Preview]
"""

import customtkinter as ctk
from typing import Callable, Optional
from app.models.voices import FEMALE_VOICES, MALE_VOICES, short_name, VoiceAssignment


class VoiceRow(ctk.CTkFrame):
    def __init__(
        self,
        master,
        assignment: VoiceAssignment,
        on_change: Callable,          # (assignment) called on any change
        on_preview: Callable,         # (assignment) called on preview click
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._assignment = assignment
        self._on_change = on_change
        self._on_preview = on_preview
        self._preview_active = False

        self._build()

    def _build(self):
        # Checkbox for selection (delete)
        self._var_selected = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            self, text="", variable=self._var_selected, width=24
        ).grid(row=0, column=0, padx=(0, 4))

        # Character name (editable on double-click)
        self._name_var = ctk.StringVar(value=self._assignment.character)
        self._name_label = ctk.CTkEntry(
            self, textvariable=self._name_var, width=100, height=28
        )
        self._name_label.grid(row=0, column=1, padx=4)
        self._name_var.trace_add("write", self._on_name_change)

        # Gender toggle
        self._gender_var = ctk.StringVar(
            value="F" if self._assignment.gender == "Female" else "M"
        )
        self._gender_btn = ctk.CTkSegmentedButton(
            self,
            values=["F", "M"],
            variable=self._gender_var,
            width=64,
            height=28,
            command=self._on_gender_change,
        )
        self._gender_btn.grid(row=0, column=2, padx=4)

        # Voice combobox
        voices = self._voices_for_gender()
        self._voice_var = ctk.StringVar(value=short_name(self._assignment.voice))
        self._voice_combo = ctk.CTkComboBox(
            self,
            values=[short_name(v) for v in voices],
            variable=self._voice_var,
            width=130,
            height=28,
            command=self._on_voice_change,
        )
        self._voice_combo.grid(row=0, column=3, padx=4)

        # Preview button
        self._preview_btn = ctk.CTkButton(
            self, text="▶", width=36, height=28,
            command=self._on_preview_click,
        )
        self._preview_btn.grid(row=0, column=4, padx=(4, 0))

    def _voices_for_gender(self):
        return FEMALE_VOICES if self._assignment.gender == "Female" else MALE_VOICES

    def _on_name_change(self, *_):
        self._assignment.character = self._name_var.get()
        self._on_change(self._assignment)

    def _on_gender_change(self, value):
        self._assignment.gender = "Female" if value == "F" else "Male"
        voices = self._voices_for_gender()
        short_names = [short_name(v) for v in voices]
        self._voice_combo.configure(values=short_names)
        # Pick first of new gender
        self._assignment.voice = voices[0]
        self._voice_var.set(short_name(voices[0]))
        self._on_change(self._assignment)

    def _on_voice_change(self, value):
        voices = self._voices_for_gender()
        for v in voices:
            if short_name(v) == value:
                self._assignment.voice = v
                break
        self._on_change(self._assignment)

    def _on_preview_click(self):
        self._on_preview(self._assignment)

    def set_preview_state(self, active: bool):
        self._preview_active = active
        self._preview_btn.configure(text="■" if active else "▶")

    @property
    def selected(self) -> bool:
        return self._var_selected.get()

    @property
    def assignment(self) -> VoiceAssignment:
        return self._assignment
