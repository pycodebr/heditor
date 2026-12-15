import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import cleankit as ck  # noqa: E402


def touch(path: Path, size: int = 10) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)
    return path


@pytest.fixture
def work(tmp_path):
    w = tmp_path / "work"
    touch(w / "plan.json")
    touch(w / "prepare.py")
    touch(w / "DESIGN.md")
    touch(w / "source/take.mov", 100)
    touch(w / "gen/persona-1.png")
    touch(w / "gen/clip.mp4")
    touch(w / "render/render.mp4", 50)
    touch(w / "render/reel-final.mp4", 50)
    touch(w / "clips/raw-0.mp4", 30)
    touch(w / "clips/list.txt")
    for name in ("master.wav", "premaster.wav", "voice-raw.wav", "camera-hd.mp4", "camera-src.mp4", "matte-person.mp4"):
        touch(w / "composition/assets" / name, 20)
    touch(w / "composition/assets/screen-recording.mp4", 20)
    touch(w / "composition/assets/stock/mixkit-1.mp4", 20)
    touch(w / "composition/assets/card.png")
    touch(w / "composition/index.html")
    touch(w / "depth/depth.npy", 40)
    touch(w / "qa/final/f-000.03.png")
    touch(w / "qa/final-contact-sheet.jpg")
    return w


def test_refuses_before_delivery(work):
    with pytest.raises(SystemExit):
        ck.clean(work)


def test_cleans_only_regenerable_media(work):
    touch(work / "qa/final-verification.json")
    report = ck.clean(work)
    gone = ["render/render.mp4", "clips/raw-0.mp4", "composition/assets/master.wav",
            "composition/assets/camera-hd.mp4", "composition/assets/matte-person.mp4", "depth/depth.npy",
            "qa/final/f-000.03.png"]
    kept = ["source/take.mov", "gen/clip.mp4", "gen/persona-1.png", "render/reel-final.mp4", "clips/list.txt",
            "composition/assets/screen-recording.mp4", "composition/assets/stock/mixkit-1.mp4",
            "composition/assets/card.png", "composition/index.html", "qa/final-contact-sheet.jpg", "DESIGN.md"]
    assert all(not (work / p).exists() for p in gone)
    assert all((work / p).exists() for p in kept)
    assert report["kept_finals"] == ["reel-final.mp4"]
    assert json.loads((work / "qa/clean.json").read_text())["files"] == report["files"]


def test_dry_run_and_keep_render(work):
    touch(work / "qa/final-verification.json")
    report = ck.clean(work, dry_run=True)
    assert report["files"] > 0 and (work / "render/render.mp4").exists()
    ck.clean(work, keep_render=True)
    assert (work / "render/render.mp4").exists()
    assert not (work / "composition/assets/voice-raw.wav").exists()


def test_final_named_outside_the_work_dir(tmp_path, work):
    (work / "render/reel-final.mp4").unlink()
    outside = touch(tmp_path / "entrega/reel.mp4", 50)
    (work / "qa/final-verification.json").write_text(json.dumps({"file": str(outside)}))
    report = ck.clean(work)
    assert report["kept_finals"] == ["reel.mp4"] and outside.exists()
    assert not (work / "render/render.mp4").exists()
