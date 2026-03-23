"""
Persistent user configuration backed by config.json.
Uses appdirs to locate the correct OS-specific config directory.
Writes are debounced (500 ms) to avoid excessive IO on slider drag.
"""

import json
import os
import threading
from pathlib import Path

try:
    from appdirs import user_config_dir
except ImportError:
    def user_config_dir(app): return str(Path.home() / ".config" / app)

APP_NAME = "DialogueTTS"
_CONFIG_DIR = Path(user_config_dir(APP_NAME))
CONFIG_PATH = _CONFIG_DIR / "config.json"

DEFAULT_CONFIG: dict = {
    "rate": -10,
    "silence_ms": 500,
    "repeat_count": 2,
    "repeat_pause_s": 5,
    "section_pause_s": 10,
    "section_announcement": True,
    "merge_audio": False,
    "normalize_dbfs": -3.0,
    "output_dir": str(Path.home() / "Desktop"),
    "base_name": "dialogue",
    "theme": "dark",
    "voice_assignments": {},
    "last_template": "Default",
}

_current: dict = {}
_timer: threading.Timer | None = None
_lock = threading.Lock()


def load() -> dict:
    global _current
    _CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    _current = {**DEFAULT_CONFIG, **data}
    return _current


def get(key: str, default=None):
    if not _current:
        load()
    return _current.get(key, DEFAULT_CONFIG.get(key, default))


def set_value(key: str, value):
    """Update a config value and schedule a debounced write."""
    global _timer
    if not _current:
        load()
    _current[key] = value
    with _lock:
        if _timer is not None:
            _timer.cancel()
        _timer = threading.Timer(0.5, _flush)
        _timer.daemon = True
        _timer.start()


def set_many(updates: dict):
    for k, v in updates.items():
        _current[k] = v
    with _lock:
        global _timer
        if _timer is not None:
            _timer.cancel()
        _timer = threading.Timer(0.5, _flush)
        _timer.daemon = True
        _timer.start()


def _flush():
    _CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(
        json.dumps(_current, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
