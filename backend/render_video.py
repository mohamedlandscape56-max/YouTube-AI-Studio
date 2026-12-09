"""Local FFmpeg renderer for YouTube AI Studio production manifests.

Run from the backend directory:
  python render_video.py --manifest production.json --project-dir ./my_video

The script uses only local files and never uploads or publishes anything.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}
SUPPORTED_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS


class RenderError(ValueError):
    """Raised when the local render project is incomplete or invalid."""


def _inside_project(project_dir: Path, relative_path: str) -> Path:
    candidate = (project_dir / relative_path).resolve()
    root = project_dir.resolve()
    if candidate != root and root not in candidate.parents:
        raise RenderError(f"Asset path must stay inside the project folder: {relative_path}")
    return candidate


def validate_project(manifest: dict[str, Any], project_dir: Path) -> tuple[list[tuple[Path, float]], int, int, int]:
    scenes = manifest.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise RenderError("Manifest must contain a non-empty scenes list.")

    profile = manifest.get("render_profile") or {}
    ratio = profile.get("aspect_ratio")
    if ratio == "9:16":
        width, height = 1080, 1920
    elif ratio == "16:9":
        width, height = 1920, 1080
    else:
        raise RenderError("Unsupported render profile. Expected 9:16 or 16:9.")

    fps = profile.get("frame_rate", 30)
    if not isinstance(fps, int) or fps < 1 or fps > 60:
        raise RenderError("Frame rate must be an integer between 1 and 60.")

    prepared: list[tuple[Path, float]] = []
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise RenderError(f"Scene {index} must be an object.")
        asset_name = scene.get("asset_filename")
        duration = scene.get("estimated_duration_seconds")
        if not isinstance(asset_name, str) or not asset_name.strip():
            raise RenderError(f"Scene {index} is missing asset_filename.")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0 or duration > 3600:
            raise RenderError(f"Scene {index} duration must be between 0 and 3600 seconds.")
        asset = _inside_project(project_dir, asset_name)
        if asset.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise RenderError(
                f"Unsupported media type for scene {index}: {asset.suffix or '(no extension)'}. "
                f"Use images ({', '.join(sorted(IMAGE_EXTENSIONS))}) or videos ({', '.join(sorted(VIDEO_EXTENSIONS))})."
            )
        if not asset.is_file():
            raise RenderError(f"Missing media for scene {index}: {asset}")
        prepared.append((asset, float(duration)))
    return prepared, width, height, fps


def _run(command: list[str]) -> None:
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0:
        details = (completed.stderr or completed.stdout or "Unknown FFmpeg error")[-5000:]
        raise RenderError(details)


def _concat_quote(path: Path) -> str:
    return str(path.resolve()).replace("'", "'\\''")


def render_project(
    manifest_path: Path,
    project_dir: Path,
    output_path: Path,
    voiceover_path: Path | None = None,
) -> Path:
    if not shutil.which("ffmpeg"):
        raise RenderError("FFmpeg was not found. Install FFmpeg and make sure it is available on PATH.")
    manifest_path = manifest_path.resolve()
    project_dir = project_dir.resolve()
    output_path = output_path.resolve()
    if not manifest_path.is_file():
        raise RenderError(f"Manifest file not found: {manifest_path}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RenderError(f"Could not read manifest JSON: {exc}") from None
    if not isinstance(manifest, dict):
        raise RenderError("Manifest JSON must be an object.")

    prepared, width, height, fps = validate_project(manifest, project_dir)
    if voiceover_path is not None:
        voiceover_path = voiceover_path.resolve()
        if not voiceover_path.is_file():
            raise RenderError(f"Voiceover file not found: {voiceover_path}")
        if voiceover_path == output_path:
            raise RenderError("Output file cannot overwrite the voiceover.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    total_duration = sum(duration for _, duration in prepared)
    with tempfile.TemporaryDirectory(prefix="youtube-ai-studio-") as temp_name:
        temp_dir = Path(temp_name)
        clip_paths: list[Path] = []
        for index, (asset, duration) in enumerate(prepared, start=1):
            clip_path = temp_dir / f"scene_{index:03}.mp4"
            if asset.suffix.lower() in IMAGE_EXTENSIONS:
                input_args = ["-loop", "1", "-framerate", str(fps), "-t", str(duration), "-i", str(asset)]
            else:
                input_args = ["-stream_loop", "-1", "-i", str(asset)]
            filters = (
                f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height},setsar=1,fps={fps},format=yuv420p"
            )
            command = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                *input_args,
                "-vf", filters, "-an", "-t", str(duration),
                "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                "-pix_fmt", "yuv420p", str(clip_path),
            ]
            _run(command)
            clip_paths.append(clip_path)

        concat_file = temp_dir / "concat.txt"
        concat_file.write_text(
            "".join(f"file '{_concat_quote(path)}'\n" for path in clip_paths),
            encoding="utf-8",
        )
        joined = temp_dir / "joined.mp4"
        _run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-c", "copy", str(joined),
        ])

        if voiceover_path:
            _run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(joined), "-i", str(voiceover_path),
                "-map", "0:v:0", "-map", "1:a:0",
                "-af", "apad", "-t", str(total_duration),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(output_path),
            ])
        else:
            shutil.copy2(joined, output_path)

    captions = manifest.get("captions_srt")
    if isinstance(captions, str) and captions.strip():
        output_path.with_suffix(".srt").write_text(captions, encoding="utf-8-sig")
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a YouTube AI Studio manifest with local FFmpeg.")
    parser.add_argument("--manifest", default="production.json", help="Path to the API manifest JSON.")
    parser.add_argument("--project-dir", default=".", help="Folder containing the media/ directory.")
    parser.add_argument("--output", default="output.mp4", help="Output MP4 path.")
    parser.add_argument("--voiceover", default=None, help="Optional narration audio file (WAV/MP3/AAC, etc.).")
    args = parser.parse_args()
    try:
        result = render_project(
            Path(args.manifest), Path(args.project_dir), Path(args.output),
            Path(args.voiceover) if args.voiceover else None,
        )
    except RenderError as exc:
        parser.exit(2, f"Render failed: {exc}\n")
    print(f"Video created: {result}")
    subtitle_path = result.with_suffix(".srt")
    if subtitle_path.exists():
        print(f"Subtitles created: {subtitle_path}")
    print("Nothing was uploaded or published.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
