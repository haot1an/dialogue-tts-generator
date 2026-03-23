"""
Core TTS generation engine.
Ported and extended from generate_dialogues.py.

Threading contract:
  - build_all() runs inside asyncio.run() in a WorkerThread.
  - progress_cb and done_cb are called via root.after(0, ...) from the
    caller wrapper in threading_helpers.py — NOT called directly here.
    Instead, we call the raw callbacks; the wrapper does the after() routing.
"""

import asyncio
import os
import glob
import threading
import tempfile
from dataclasses import dataclass
from typing import List, Callable, Optional, Dict

import edge_tts
from edge_tts.exceptions import NoAudioReceived

try:
    import aiohttp
    _AIOHTTP_ERRORS = (aiohttp.ClientError,)
except ImportError:
    _AIOHTTP_ERRORS = ()

from pydub import AudioSegment

from app.core.parser import DialogueSection, DialogueLine
from app.models.voices import VoiceAssignment, ANNOUNCEMENT_VOICE


# ── Exceptions ───────────────────────────────────────────────────

class GenerationCancelled(Exception):
    pass


# ── Result type ──────────────────────────────────────────────────

@dataclass
class GenerationResult:
    success: bool
    output_paths: List[str]
    error_message: Optional[str] = None
    cancelled: bool = False


# ── Low-level synthesis ──────────────────────────────────────────

async def synthesize_with_retry(
    text: str,
    voice: str,
    rate: str,
    out_path: str,
    stop_event: threading.Event,
    retries: int = 3,
    log_cb: Optional[Callable] = None,
):
    for attempt in range(retries):
        if stop_event.is_set():
            raise GenerationCancelled()
        try:
            await edge_tts.Communicate(text, voice, rate=rate).save(out_path)
            return
        except (NoAudioReceived, *_AIOHTTP_ERRORS, Exception) as exc:
            if attempt == retries - 1:
                raise
            wait = 2 ** attempt
            if log_cb:
                log_cb(f"[RETRY {attempt+1}/{retries}] {exc} — retrying in {wait}s")
            await asyncio.sleep(wait)


# ── Per-section generation ────────────────────────────────────────

async def build_section(
    section: DialogueSection,
    voice_map: Dict[str, VoiceAssignment],
    rate: str,
    silence_ms: int,
    out_path: str,
    stop_event: threading.Event,
    progress_cb: Callable,   # (current, total, char, text_preview)
    log_cb: Callable,
    target_dbfs: float,
) -> str:
    """Generate one section's MP3. Returns out_path."""
    lines = section.lines
    total = len(lines)

    with tempfile.TemporaryDirectory(prefix="_tts_sec_") as tmp_dir:
        seg_files = []
        for idx, line in enumerate(lines):
            if stop_event.is_set():
                raise GenerationCancelled()

            va = voice_map.get(line.character)
            if va is None:
                # Fallback: use first available voice
                from app.models.voices import FEMALE_VOICES
                voice = FEMALE_VOICES[0]
            else:
                voice = va.voice

            seg_path = os.path.join(tmp_dir, f"line_{idx:04d}.mp3")
            progress_cb(idx + 1, total, line.character,
                        line.text[:60] + ("…" if len(line.text) > 60 else ""))
            log_cb(f"[{idx+1}/{total}] {line.character}: {line.text[:50]}")

            await synthesize_with_retry(
                line.text, voice, rate, seg_path, stop_event, log_cb=log_cb
            )
            seg_files.append(seg_path)

        if stop_event.is_set():
            raise GenerationCancelled()

        # Assemble with pydub
        log_cb(f"[concat] merging {len(seg_files)} segments → {os.path.basename(out_path)}")
        silence = AudioSegment.silent(duration=silence_ms)
        result = AudioSegment.empty()
        for i, fp in enumerate(seg_files):
            result += AudioSegment.from_mp3(fp)
            if i < len(seg_files) - 1:
                result += silence

        # Volume normalise
        if result.max_dBFS > float('-inf'):
            gain = target_dbfs - result.max_dBFS
            result = result.apply_gain(gain)

        result.export(out_path, format="mp3", bitrate="128k")
        log_cb(f"[done] {os.path.basename(out_path)}")

    return out_path


# ── Announcement synthesis ────────────────────────────────────────

async def synthesize_announcement(
    section_index: int,
    out_path: str,
    stop_event: threading.Event,
    log_cb: Callable,
) -> str:
    text = f"Section {section_index}. Section {section_index}."
    await synthesize_with_retry(
        text, ANNOUNCEMENT_VOICE, "+0%", out_path, stop_event, log_cb=log_cb
    )
    return out_path


# ── Main entry ────────────────────────────────────────────────────

async def build_all(
    sections: List[DialogueSection],
    voice_map: Dict[str, VoiceAssignment],
    rate: str,
    silence_ms: int,
    output_dir: str,
    base_name: str,
    stop_event: threading.Event,
    progress_cb: Callable,   # (current, total, char, preview, section_idx)
    log_cb: Callable,
    target_dbfs: float = -3.0,
    # Exam/classroom options
    section_announcement: bool = False,
    repeat_count: int = 1,
    repeat_pause_ms: int = 5000,
    section_pause_ms: int = 10000,
    merge_audio: bool = False,
    ding_path: Optional[str] = None,
) -> GenerationResult:
    os.makedirs(output_dir, exist_ok=True)
    output_paths = []

    assembled_segments: List[AudioSegment] = []

    for sec_idx, section in enumerate(sections):
        if stop_event.is_set():
            return GenerationResult(success=False, output_paths=output_paths,
                                    cancelled=True)

        # 1. Raw dialogue MP3
        raw_name = (f"{base_name}_{section.index}.mp3"
                    if len(sections) > 1 else f"{base_name}.mp3")
        raw_path = os.path.join(output_dir, raw_name)

        def _prog(cur, tot, char, preview):
            progress_cb(cur, tot, char, preview, section.index)

        await build_section(
            section, voice_map, rate, silence_ms, raw_path,
            stop_event, _prog, log_cb, target_dbfs
        )

        # 2. Assemble (announcement + repeat + pauses)
        assembled = await _assemble(
            raw_path=raw_path,
            section_index=section.index,
            section_announcement=section_announcement,
            repeat_count=repeat_count,
            repeat_pause_ms=repeat_pause_ms,
            section_pause_ms=section_pause_ms,
            stop_event=stop_event,
            log_cb=log_cb,
            ding_path=ding_path,
        )

        if merge_audio:
            assembled_segments.append(assembled)
        else:
            # Overwrite raw file with assembled version
            assembled.export(raw_path, format="mp3", bitrate="128k")

        output_paths.append(raw_path)

    # 3. Optional merge
    if merge_audio and assembled_segments and not stop_event.is_set():
        full_path = os.path.join(output_dir, f"{base_name}_full.mp3")
        log_cb(f"[merge] combining {len(assembled_segments)} sections → {base_name}_full.mp3")
        full = sum(assembled_segments, AudioSegment.empty())
        if full.max_dBFS > float('-inf'):
            full = full.apply_gain(target_dbfs - full.max_dBFS)
        full.export(full_path, format="mp3", bitrate="128k")
        output_paths.append(full_path)
        log_cb(f"[done] {base_name}_full.mp3")

    return GenerationResult(
        success=True,
        output_paths=output_paths,
        cancelled=stop_event.is_set(),
    )


async def _assemble(
    raw_path: str,
    section_index: int,
    section_announcement: bool,
    repeat_count: int,
    repeat_pause_ms: int,
    section_pause_ms: int,
    stop_event: threading.Event,
    log_cb: Callable,
    ding_path: Optional[str],
) -> AudioSegment:
    """Wrap dialogue with announcement, repeats, and pauses."""
    base = AudioSegment.from_mp3(raw_path)
    result = AudioSegment.empty()

    if section_announcement:
        # ding
        if ding_path and os.path.isfile(ding_path):
            result += AudioSegment.from_mp3(ding_path)
            result += AudioSegment.silent(300)
        # "Section N. Section N."
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            ann_path = f.name
        try:
            await synthesize_announcement(section_index, ann_path, stop_event, log_cb)
            result += AudioSegment.from_mp3(ann_path)
            result += AudioSegment.silent(800)
        finally:
            if os.path.exists(ann_path):
                os.unlink(ann_path)

    for i in range(max(1, repeat_count)):
        result += base
        if i < repeat_count - 1:
            result += AudioSegment.silent(repeat_pause_ms)

    result += AudioSegment.silent(section_pause_ms)
    return result
