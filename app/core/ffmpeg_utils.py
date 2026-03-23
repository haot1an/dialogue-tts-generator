"""
Resolve ffmpeg path:
  1. Bundled vendor/ffmpeg/ffmpeg.exe (PyInstaller _MEIPASS)
  2. System PATH (dev / user-installed)
Then configure pydub to use it.
"""

import os
import sys
import shutil

# Root of the repo when running from source
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(os.path.dirname(_THIS_DIR))   # tts_gui/


def get_ffmpeg_path() -> str:
    if getattr(sys, "frozen", False):
        base = sys._MEIPASS
    else:
        base = _REPO_ROOT

    # Windows bundled binary
    for candidate in [
        os.path.join(base, "vendor", "ffmpeg", "ffmpeg.exe"),
        os.path.join(base, "vendor", "ffmpeg", "ffmpeg"),
    ]:
        if os.path.isfile(candidate):
            return candidate

    # System PATH fallback
    found = shutil.which("ffmpeg")
    if found:
        return found

    raise FileNotFoundError(
        "ffmpeg not found.\n\n"
        "The application bundle may be corrupted — please reinstall.\n"
        "Alternatively, install ffmpeg and add it to your system PATH."
    )


def init_pydub() -> str:
    """Call once at startup. Returns the ffmpeg path used."""
    from pydub import AudioSegment
    path = get_ffmpeg_path()
    AudioSegment.converter = path
    AudioSegment.ffmpeg = path
    AudioSegment.ffprobe = path.replace("ffmpeg", "ffprobe")
    return path
