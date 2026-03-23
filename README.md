# Dialogue TTS Generator

A Windows desktop application for converting multi-character English dialogue scripts into MP3 audio files using Microsoft Edge TTS neural voices. Designed for English listening comprehension practice, classroom use, and exam preparation.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Screenshots

> The application uses a three-column layout with a built-in dark/light theme toggle.

```
┌─────────────────────────────────────────────────────────────────┐
│  Dialogue TTS Generator   [🌐 Connected]            [☀ / 🌙]   │
├──────────────────┬──────────────────────┬───────────────────────┤
│  Dialogue Text   │  Voice Assignment    │  Exam / Teaching      │
│                  │                      │  Options              │
│  [Import .txt]   │  Alice  [F] [Aria▼] [▶]  │                   │
│  [Text editor]   │  Bob    [M] [Andrew▼][▶]  │  □ Announcement  │
│                  │  [+ Add] [− Delete]  │  Repeat: 2×           │
│  Speed:          │                      │  Section pause: 10s   │
│  [Slow][Normal]  │  Output folder …     │  □ Merge to one file  │
│  [Fast][Exam]    │  Base name …         │  Volume: -3 dBFS      │
├──────────────────┴──────────────────────┴───────────────────────┤
│  [Generate MP3]  [■ Stop]   ████████░░░   Section 1 • 8/20…    │
├─────────────────────────────────────────────────────────────────┤
│  🎵 dialogue_1.mp3  [◀◀][▶/⏸][▶▶]   00:45 ────●──── 02:13    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Features

### Core TTS
- **Microsoft Edge Neural Voices** — 12 high-quality en-US voices, no API key required
- **Auto gender detection** — built-in dictionary of ~500 common English names auto-assigns Female/Male voice
- **Per-character voice assignment** — each character gets their own voice with a dropdown selector
- **Single-line preview** — click ▶ on any character row to hear their voice before generating

### Text Input
- **Import .txt files** or paste text directly into the editor
- **Multi-section support** — use `=== Dialogue N ===` separators to define multiple sections in one file
- **Automatic text cleaning** — strips tabs, normalises smart quotes (`"` → `"`), collapses extra blank lines
- **Flexible format** — supports Chinese character names, full-width colons (`：`), bracket annotations `(Narrator)`, and comment lines starting with `#`

### Speed Control
| Preset | Rate | Use case |
|--------|------|----------|
| Slow | −20% | Beginners, first listen |
| Normal | 0% | Standard pace |
| Fast | +20% | Native-speed simulation |
| Exam | −10% | Exam listening standard (default) |

Fine-tune slider available for any value between −50% and +50%.

### Exam / Classroom Mode
- **Section announcement** — automatically inserts *"Section 1. Section 1."* (with optional ding sound) before each section
- **Repeat N times** — play each dialogue section 1–5 times
- **Configurable pauses** — set pause duration between repeats and between sections (0–60 s)
- **Merge to one file** — combines all sections (with announcements and pauses) into a single `_full.mp3`
- **Volume normalisation** — normalises output to a target dBFS level (−1 / −3 / −6 / −9 / −12 dBFS)

### Reliability
- **Auto-retry** — retries failed TTS requests 3 times with exponential back-off (1 s → 2 s → 4 s)
- **Stop button** — cancel generation mid-way; completed files are kept
- **Network status indicator** — checks connectivity to Microsoft TTS service on startup and every 60 s
- **ffmpeg path detection** — automatically finds bundled or system-installed ffmpeg

### Preferences
- **Voice templates** — save and reload character→voice mappings (e.g. "Exam Set A", "Story Pack")
- **Persistent config** — all settings (speed, pauses, output folder, theme) are saved to `config.json` and restored on next launch
- **Dark / Light theme** — toggle at any time

---

## Dialogue Text Format

```
=== Dialogue 1 ===
# This is a comment and will be ignored

Alice: Good morning! Did you sleep well?
Bob: Not really. My neighbor decided 3am was the perfect time to practice drums.
Alice: That's terrible. Have you talked to them?
Bob: I tried. They said the neighbors on the other side encouraged them.

=== Dialogue 2 ===
(Narrator) Tom: Walks into the room nervously.
Lily: Tom, where have you been? We've been looking for you for ten minutes.
Tom: I'm outside City Hall, and I have a serious problem.
```

**Rules:**
- One line per speech turn: `CharacterName: dialogue text`
- `=== Dialogue N ===` (or `=== N ===`) marks a new section → separate output file
- Lines starting with `#` are ignored
- Bracket prefixes like `(Narrator)` or `[Stage direction]` are stripped from the character name
- Chinese names and full-width colons (`：`) are fully supported

---

## Available Voices

| Gender | Voice | Character |
|--------|-------|-----------|
| Female | AriaNeural | Expressive, lively — great for casual dialogue |
| Female | EmmaNeural | Warm, natural |
| Female | MichelleNeural | Clear, professional |
| Female | JennyNeural | Friendly, conversational |
| Female | AnaNeural | Gentle, soft |
| Male | AndrewNeural | Casual, youthful |
| Male | RogerNeural | Mature, authoritative |
| Male | BrianNeural | Relaxed, easygoing |
| Male | ChristopherNeural | Deep, clear |
| Male | EricNeural | Natural, neutral |
| Male | GuyNeural | Standard broadcast |
| Male | SteffanNeural | Warm, confident |

All voices are `en-US` Neural and require an internet connection (Microsoft Edge TTS service, free, no account needed).

---

## Installation

### Requirements
- Python 3.10 or later
- [ffmpeg](https://ffmpeg.org/download.html) — must be in your system `PATH`, or placed at `vendor/ffmpeg/ffmpeg.exe`
- Internet connection (for TTS synthesis)

### Install dependencies

```bash
pip install edge-tts customtkinter pygame pydub appdirs
```

Or install everything at once:

```bash
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

---

## ffmpeg Setup

ffmpeg is required for audio concatenation and volume normalisation.

**Option A — System install (recommended for development):**

```bash
# Windows (with winget)
winget install ffmpeg

# Or download from https://ffmpeg.org/download.html
# and add the bin/ folder to your system PATH
```

**Option B — Bundle alongside the app:**

Place `ffmpeg.exe` at:
```
tts_gui/
└── vendor/
    └── ffmpeg/
        └── ffmpeg.exe
```
The app checks this location first before falling back to PATH.

---

## Building a Standalone .exe (Windows)

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. Place `ffmpeg.exe` in `vendor/ffmpeg/ffmpeg.exe`

3. (Optional) Add a 256×256 icon at `assets/icon.ico`

4. Build:
   ```bash
   pyinstaller tts_gui.spec --clean --noconfirm
   ```

5. The output is a self-contained folder at `dist/DialogueTTSGenerator/`.
   Zip and distribute — no Python or ffmpeg installation required on the target machine.

> **Estimated package size:** ~120 MB (ffmpeg accounts for ~80 MB)

---

## Project Structure

```
tts_gui/
├── main.py                        # Entry point
├── requirements.txt
├── tts_gui.spec                   # PyInstaller build config
├── assets/
│   ├── icon.ico                   # App icon (add your own)
│   └── ding.mp3                   # Section announcement chime
├── vendor/
│   └── ffmpeg/
│       └── ffmpeg.exe             # (place here for bundled builds)
└── app/
    ├── window.py                  # Main window, panel assembly
    ├── models/
    │   ├── voices.py              # Voice list + VoiceAssignment dataclass
    │   └── name_gender.py         # English name → gender dictionary
    ├── core/
    │   ├── parser.py              # Text cleaning and dialogue parsing
    │   ├── generator.py           # Async TTS generation with retry/cancel
    │   └── ffmpeg_utils.py        # ffmpeg path resolution + pydub init
    ├── utils/
    │   ├── config.py              # Persistent settings (config.json)
    │   ├── templates.py           # Voice template save/load
    │   └── threading_helpers.py   # Worker thread + asyncio bridge
    ├── panels/
    │   ├── text_panel.py          # Left: text editor + speed controls
    │   ├── voice_panel.py         # Centre: voice rows + output settings
    │   ├── exam_panel.py          # Right: exam/classroom options
    │   ├── bottom_bar.py          # Generate button + progress + log
    │   └── player_bar.py          # Built-in MP3 player
    └── widgets/
        └── voice_row.py           # Single character row widget
```

---

## Configuration

Settings are saved automatically to:

| OS | Path |
|----|------|
| Windows | `%APPDATA%\DialogueTTS\config.json` |
| macOS | `~/Library/Application Support/DialogueTTS/config.json` |
| Linux | `~/.config/DialogueTTS/config.json` |

Voice templates are stored in a `templates/` subfolder of the same directory.

---

## Limitations

- Requires an internet connection — Microsoft Edge TTS is a cloud service
- English (`en-US`) voices only in the current voice list; other locales can be added manually in `app/models/voices.py`
- Very long lines (>500 characters) may be silently truncated by the TTS service; split them manually
- Audio playback in the built-in player requires pygame; if pygame is unavailable the player is silently disabled

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

## Acknowledgements

- [edge-tts](https://github.com/rany2/edge-tts) — Python wrapper for Microsoft Edge's TTS service
- [customtkinter](https://github.com/TomSchimansky/CustomTkinter) — modern tkinter UI framework
- [pydub](https://github.com/jiaaro/pydub) — audio manipulation library
- [pygame](https://www.pygame.org/) — audio playback
