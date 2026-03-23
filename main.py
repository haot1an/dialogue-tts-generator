#!/usr/bin/env python3
"""
Dialogue TTS Generator — Entry point.

Steps:
1. Locate ffmpeg and initialise pydub
2. Load user config
3. Launch main window
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# ── Resolve paths ──────────────────────────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

from app.core.ffmpeg_utils import init_pydub
from app.utils import config as cfg


def _find_ding() -> str | None:
    candidates = [
        os.path.join(_HERE, "assets", "ding.mp3"),
    ]
    if getattr(sys, "frozen", False):
        candidates.append(os.path.join(sys._MEIPASS, "assets", "ding.mp3"))
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def main():
    # Verify ffmpeg before opening window
    try:
        ffmpeg_path = init_pydub()
    except FileNotFoundError as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Missing Dependency", str(e))
        root.destroy()
        sys.exit(1)

    # Load config
    cfg.load()

    # Launch GUI
    from app.window import MainWindow
    app = MainWindow(ffmpeg_path=ffmpeg_path, ding_path=_find_ding())
    app.mainloop()


if __name__ == "__main__":
    main()
