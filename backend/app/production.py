"""Local-first video production planning utilities.

This module prepares scene manifests and SRT captions. It does not render,
download, or publish media; rendering is intentionally delegated to the creator's
local machine and rights-cleared assets.
"""
import re
from typing import Literal

from pydantic import BaseModel, Field


class ProductionPrepareRequest(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    script: str = Field(min_length=20, max_length=30000)
    language: Literal["ar", "en"] = "ar"
    format: Literal["shorts", "long_form"] = "shorts"
    words_per_minute: int = Field(default=145, ge=80, le=220)


def _split_script(script: str) -> list[str]:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", script) if part.strip()]
    chunks: list[str] = []
    for paragraph in paragraphs:
        sentences = [s.strip() for s in re.split(r"(?<=[.!?؟。])\s+", paragraph) if s.strip()]
        if len(sentences) > 1:
            current = ""
            for sentence in sentences:
                candidate = f"{current} {sentence}".strip()
                if len(candidate.split()) > 42 and current:
                    chunks.append(current)
                    current = sentence
                else:
                    current = candidate
            if current:
                chunks.append(current)
        else:
            chunks.append(paragraph)
    return chunks


def _timestamp(seconds: float) -> str:
    total_ms = max(0, round(seconds * 1000))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def prepare_production(payload: ProductionPrepareRequest) -> dict:
    chunks = _split_script(payload.script)
    if not chunks:
        raise ValueError("The script does not contain usable text.")

    seconds_per_word = 60 / payload.words_per_minute
    scenes = []
    srt_blocks = []
    cursor = 0.0
    for index, narration in enumerate(chunks, start=1):
        word_count = len(narration.split())
        duration = max(3.0, min(12.0 if payload.format == "shorts" else 20.0,
                                word_count * seconds_per_word))
        start, end = cursor, cursor + duration
        scene_id = f"scene_{index:02}"
        scenes.append({
            "scene_id": scene_id,
            "narration": narration,
            "estimated_duration_seconds": round(duration, 2),
            "word_count": word_count,
            "visual_direction": "Choose a relevant original shot, creator-owned image, public-domain asset, or properly licensed clip.",
            "asset_filename": f"media/{scene_id}.mp4",
            "asset_status": "needs_user_asset",
        })
        srt_blocks.append(
            f"{index}\n{_timestamp(start)} --> {_timestamp(end)}\n{narration}"
        )
        cursor = end

    is_shorts = payload.format == "shorts"
    return {
        "title": payload.title,
        "language": payload.language,
        "format": payload.format,
        "render_profile": {
            "aspect_ratio": "9:16" if is_shorts else "16:9",
            "resolution": "1080x1920" if is_shorts else "1920x1080",
            "frame_rate": 30,
            "container": "mp4",
            "video_codec": "libx264",
            "audio_codec": "aac",
        },
        "estimated_duration_seconds": round(cursor, 2),
        "scene_count": len(scenes),
        "scenes": scenes,
        "captions_srt": "\n\n".join(srt_blocks) + "\n",
        "asset_requirements": {
            "voiceover": "Add narration.wav or narration.mp3, or record narration locally.",
            "scene_media": "Add one media file for each scene using the asset_filename shown above.",
            "rights": "Use only creator-owned, public-domain, or properly licensed media. Record attribution where required.",
        },
        "local_rendering": {
            "required": True,
            "tool": "FFmpeg",
            "ready_to_render": False,
            "reason": "The manifest is prepared, but scene media and narration have not been supplied.",
        },
        "notice": (
            "This is a production blueprint, not a rendered video. Durations are estimates based on "
            "word count and the selected speaking rate. Review Arabic caption timing and line breaks "
            "before export. No media is downloaded and nothing is published."
        ),
    }
