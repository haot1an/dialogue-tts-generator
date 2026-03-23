"""
Dialogue text parser.

Input format:
    === Dialogue 1 ===       (optional section separator)
    # comment line           (ignored)
    Alice: Hello there!
    张三：你好！              (Chinese name + full-width colon)
    (Narrator) Bob: Walks in. (bracket annotation stripped)

Supports:
- ASCII and full-width colon  : / ：
- Chinese character names
- Bracket-prefix annotations  (text) / [text] / （text）/ 【text】
- Smart quotes → straight quotes
- Multi-blank-line collapsing
"""

import re
from dataclasses import dataclass, field
from typing import List, Tuple, OrderedDict as ODict
from collections import OrderedDict


# ── regexes ──────────────────────────────────────────────────────

SECTION_RE = re.compile(r'={2,}\s*(?:Dialogue\s*)?\d*\s*={2,}', re.IGNORECASE)

# Bracket prefix: (text)  [text]  （text）  【text】
BRACKET_PREFIX_RE = re.compile(
    r'^[\(\[（【][^\)\]）】]*[\)\]）】]\s*'
)

# Character + colon (ASCII : or full-width ：)
DIALOGUE_RE = re.compile(
    r'^(?P<char>[^:：\n]+?)\s*[:：]\s*(?P<text>.+)$'
)

COMMENT_RE = re.compile(r'^\s*#')
BLANK_RE = re.compile(r'^\s*$')


# ── data types ───────────────────────────────────────────────────

@dataclass
class DialogueLine:
    character: str
    text: str


@dataclass
class DialogueSection:
    index: int                         # 1-based
    lines: List[DialogueLine] = field(default_factory=list)

    @property
    def characters(self) -> List[str]:
        """Deduplicated ordered list of character names."""
        seen = OrderedDict()
        for ln in self.lines:
            seen[ln.character] = True
        return list(seen.keys())


# ── text cleaning ────────────────────────────────────────────────

def clean_text(raw: str) -> str:
    text = raw.replace('\r\n', '\n').replace('\r', '\n')
    text = re.sub(r'\t', ' ', text)
    # Smart / curly quotes → straight
    text = re.sub(r'["\u201c\u201d\u201e]', '"', text)
    text = re.sub(r"['\u2018\u2019\u201a]", "'", text)
    # Collapse 3+ blank lines → 2
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Strip trailing spaces per line
    text = re.sub(r'[ \t]+$', '', text, flags=re.MULTILINE)
    return text.strip()


# ── parsing ──────────────────────────────────────────────────────

def parse(raw: str) -> List[DialogueSection]:
    """
    Parse cleaned (or raw) text into a list of DialogueSection.
    Always returns at least one section even if there are no separators.
    """
    text = clean_text(raw)
    lines = text.splitlines()

    sections: List[DialogueSection] = []
    current = DialogueSection(index=1)

    for raw_line in lines:
        line = raw_line.strip()

        if BLANK_RE.match(line) or COMMENT_RE.match(line):
            continue

        if SECTION_RE.match(line):
            if current.lines:
                sections.append(current)
                current = DialogueSection(index=len(sections) + 1)
            else:
                # Update index even if current is empty
                current.index = len(sections) + 1
            continue

        # Strip bracket prefix before matching dialogue
        stripped = BRACKET_PREFIX_RE.sub('', line)

        m = DIALOGUE_RE.match(stripped)
        if m:
            char = m.group('char').strip()
            text_part = m.group('text').strip()
            if char and text_part:
                current.lines.append(DialogueLine(character=char, text=text_part))

    if current.lines:
        sections.append(current)

    if not sections:
        sections.append(DialogueSection(index=1))

    return sections


def all_characters(sections: List[DialogueSection]) -> List[str]:
    """All unique characters across all sections, in order of first appearance."""
    seen: ODict[str, bool] = OrderedDict()
    for sec in sections:
        for ch in sec.characters:
            seen[ch] = True
    return list(seen.keys())
