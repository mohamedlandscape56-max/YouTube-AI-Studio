import json
import re
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DIR = REPO_ROOT / "examples" / "first-short"


def test_first_short_manifest_is_a_five_scene_vertical_arabic_project():
    manifest = json.loads((EXAMPLE_DIR / "production.json").read_text(encoding="utf-8"))

    assert manifest["language"] == "ar"
    assert manifest["format"] == "shorts"
    assert manifest["render_profile"]["aspect_ratio"] == "9:16"
    assert manifest["render_profile"]["resolution"] == "1080x1920"
    assert manifest["scene_count"] == 5
    assert len(manifest["scenes"]) == 5
    assert all(scene["asset_status"] == "needs_user_asset" for scene in manifest["scenes"])
    assert all(scene["asset_filename"].startswith("media/scene_") for scene in manifest["scenes"])
    assert manifest["local_rendering"]["ready_to_render"] is False


def test_first_short_captions_match_manifest_and_have_sequential_timestamps():
    manifest = json.loads((EXAMPLE_DIR / "production.json").read_text(encoding="utf-8"))
    srt = (EXAMPLE_DIR / "captions.srt").read_text(encoding="utf-8").strip()

    assert srt == manifest["captions_srt"].strip()
    blocks = re.split(r"\n\s*\n", srt)
    assert len(blocks) == manifest["scene_count"]

    previous_end = None
    for expected_index, block in enumerate(blocks, start=1):
        lines = block.splitlines()
        assert int(lines[0]) == expected_index
        match = re.fullmatch(
            r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})",
            lines[1],
        )
        assert match
        start, end = match.groups()
        if previous_end is not None:
            assert start == previous_end
        previous_end = end
        assert len(lines) >= 3
