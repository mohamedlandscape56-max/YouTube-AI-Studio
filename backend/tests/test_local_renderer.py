import pytest

from render_video import RenderError, validate_project


def _manifest(asset_name="media/scene_01.png"):
    return {
        "render_profile": {"aspect_ratio": "9:16", "frame_rate": 30},
        "scenes": [{"asset_filename": asset_name, "estimated_duration_seconds": 4.5}],
    }


def test_validate_project_accepts_local_image_and_vertical_profile(tmp_path):
    media = tmp_path / "media"
    media.mkdir()
    (media / "scene_01.png").write_bytes(b"image-placeholder")
    scenes, width, height, fps = validate_project(_manifest(), tmp_path)
    assert scenes[0][0].name == "scene_01.png"
    assert scenes[0][1] == 4.5
    assert (width, height, fps) == (1080, 1920, 30)


def test_validate_project_rejects_missing_media(tmp_path):
    with pytest.raises(RenderError, match="Missing media"):
        validate_project(_manifest(), tmp_path)


def test_validate_project_rejects_path_traversal(tmp_path):
    with pytest.raises(RenderError, match="must stay inside"):
        validate_project(_manifest("../outside.png"), tmp_path)


def test_validate_project_accepts_long_form_profile(tmp_path):
    media = tmp_path / "media"
    media.mkdir()
    (media / "scene_01.mp4").write_bytes(b"video-placeholder")
    manifest = _manifest("media/scene_01.mp4")
    manifest["render_profile"]["aspect_ratio"] = "16:9"
    _, width, height, _ = validate_project(manifest, tmp_path)
    assert (width, height) == (1920, 1080)
