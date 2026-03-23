from dataclasses import dataclass, field

FEMALE_VOICES = [
    "en-US-AriaNeural",
    "en-US-EmmaNeural",
    "en-US-MichelleNeural",
    "en-US-JennyNeural",
    "en-US-AnaNeural",
]

MALE_VOICES = [
    "en-US-AndrewNeural",
    "en-US-RogerNeural",
    "en-US-BrianNeural",
    "en-US-ChristopherNeural",
    "en-US-EricNeural",
    "en-US-GuyNeural",
    "en-US-SteffanNeural",
]

# Announcement voice (formal, for "Section 1")
ANNOUNCEMENT_VOICE = "en-US-GuyNeural"

ALL_VOICES = FEMALE_VOICES + MALE_VOICES


def short_name(voice: str) -> str:
    """en-US-AriaNeural  →  Aria"""
    return voice.replace("en-US-", "").replace("Neural", "")


@dataclass
class VoiceAssignment:
    character: str
    gender: str = "Female"          # "Female" | "Male"
    voice: str = "en-US-AriaNeural"

    def to_dict(self) -> dict:
        return {"gender": self.gender, "voice": self.voice}

    @classmethod
    def from_dict(cls, character: str, d: dict) -> "VoiceAssignment":
        return cls(character=character, gender=d.get("gender", "Female"),
                   voice=d.get("voice", "en-US-AriaNeural"))
