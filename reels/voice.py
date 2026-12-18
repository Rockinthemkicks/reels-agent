"""ElevenLabs narration with word-level timings (for captions + scene cuts)."""
import base64
from pathlib import Path

import requests

from .config import secret


def narrate(text: str, out_mp3: Path, cfg: dict) -> list[dict]:
    """Writes the MP3 and returns [{"word", "start", "end"}, ...]."""
    key = secret("ELEVENLABS_API_KEY", required=True)
    voice_id = cfg["voice"].get("voice_id") or secret("ELEVENLABS_VOICE_ID", required=True)
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps",
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        json={"text": text, "model_id": cfg["voice"]["model_id"],
              "voice_settings": {
                  # lower stability + some style = more expressive, less "AI narrator" (2026-12-18)
                  "stability": cfg["voice"].get("stability", 0.32),
                  "similarity_boost": cfg["voice"].get("similarity_boost", 0.8),
                  "style": cfg["voice"].get("style", 0.35),
                  "use_speaker_boost": True,
                  "speed": cfg["voice"].get("speed", 1.0)}},
        timeout=180)
    r.raise_for_status()
    data = r.json()
    out_mp3.write_bytes(base64.b64decode(data["audio_base64"]))
    return chars_to_words(data["alignment"])


def chars_to_words(al: dict) -> list[dict]:
    words, cur, start, end = [], "", None, 0.0
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"],
                        al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                words.append({"word": cur, "start": start, "end": end})
            cur, start = "", None
        else:
            if start is None:
                start = s
            cur += ch
            end = e
    if cur:
        words.append({"word": cur, "start": start, "end": end})
    return words
