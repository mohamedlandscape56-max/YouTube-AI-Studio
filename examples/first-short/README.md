# First Arabic Shorts — Production Pack

This example is the first end-to-end production test for YouTube AI Studio.

## Contents

- `script.md` — approved Egyptian Arabic narration script and visual direction.
- `production.json` — 5-scene vertical 9:16 FFmpeg manifest.
- `captions.srt` — Arabic subtitle sidecar.

## Project setup

From the repository root, create a local working folder and copy the manifest and subtitles:

```bash
mkdir -p my-first-short/media
cp examples/first-short/production.json my-first-short/production.json
cp examples/first-short/captions.srt my-first-short/captions.srt
```

Add five rights-cleared scene images to `my-first-short/media/` using these exact names:

- `scene_01.png` — creator sees an idea turn into a video project.
- `scene_02.png` — creator overwhelmed by the production workload.
- `scene_03.png` — generic AI-assisted script and storyboard workflow.
- `scene_04.png` — illustrative trend and competitor analytics; do not imply fictional figures are real.
- `scene_05.png` — finished video on a phone and closing brand/title frame.

Record or create the Arabic narration and save it as `my-first-short/narration.mp3`. Check pronunciation, pacing, and that the recording fits the 48.41-second estimated timeline. If the actual narration length differs, adjust scene durations and SRT timestamps before rendering.

## Render locally

Install FFmpeg and make sure `ffmpeg` is available in PATH. From the `backend` directory run:

```bash
python render_video.py --manifest ../my-first-short/production.json --project-dir ../my-first-short --output ../my-first-short/output.mp4 --voiceover ../my-first-short/narration.mp3
```

The renderer writes `output.mp4` and `output.srt`. Omit `--voiceover` only if you intentionally want a silent test render.

## Important

The repository contains the script, manifest, and subtitles only. It does not contain the five media assets or a voice recording, so the final MP4 cannot be rendered until those local files are supplied. No assets are uploaded to Render, and nothing is published to YouTube automatically. Use creator-owned, public-domain, or properly licensed assets.
