"""
Voice assignment templates.
Each template is a JSON file: {char_name: {gender, voice}}.
Stored in <user_config_dir>/DialogueTTS/templates/
"""

import json
from pathlib import Path
from typing import Dict, List

try:
    from appdirs import user_config_dir
except ImportError:
    def user_config_dir(app): return str(Path.home() / ".config" / app)

TEMPLATES_DIR = Path(user_config_dir("DialogueTTS")) / "templates"

# Built-in default template
_DEFAULT_TEMPLATE = {
    "_default_female": {"gender": "Female", "voice": "en-US-AriaNeural"},
    "_default_male":   {"gender": "Male",   "voice": "en-US-AndrewNeural"},
}


def _ensure_dir():
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    default_path = TEMPLATES_DIR / "Default.json"
    if not default_path.exists():
        default_path.write_text(
            json.dumps(_DEFAULT_TEMPLATE, indent=2), encoding="utf-8"
        )


def list_templates() -> List[str]:
    _ensure_dir()
    return sorted(p.stem for p in TEMPLATES_DIR.glob("*.json"))


def load_template(name: str) -> Dict[str, dict]:
    _ensure_dir()
    path = TEMPLATES_DIR / f"{name}.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_template(name: str, assignments: Dict[str, dict]):
    """assignments: {char_name: {gender, voice}}"""
    _ensure_dir()
    (TEMPLATES_DIR / f"{name}.json").write_text(
        json.dumps(assignments, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def delete_template(name: str):
    if name == "Default":
        return   # protect built-in
    path = TEMPLATES_DIR / f"{name}.json"
    if path.exists():
        path.unlink()
