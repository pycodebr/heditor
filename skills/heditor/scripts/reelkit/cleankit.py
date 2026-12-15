"""heditor clean: frees the disk a delivered cut no longer needs.

    heditor clean <work> [--dry-run] [--force] [--keep-render]

A cut leaves behind several copies of the same material: the silent render next to the finalized MP4, the
camera crops and mattes made by prepare, every stem of the mix, the cut clips and the QA frames. Once the
final file exists and was verified, all of it can be rebuilt from the source with `heditor prepare`,
`heditor produce` and `heditor render`, so it only costs disk.

What goes (only inside <work>):
    render/render.mp4, render/video.mp4, render/segments/        silent renders (short and long form)
    clips/*.mp4                                                  cut clips made by prepare
    composition/assets/<regenerable media>                       camera crops, mattes, alpha, mix stems
    *.npy / *.npz                                                depth and matte caches
    qa/**/*.png                                                  preview and final frames (sheets stay)

What stays: the source, gen/ (paid generated media), the finalized MP4s and their chapters/subtitles,
every script, plan, DESIGN.md, words, captions, contact sheets, verification JSON, fonts, images, stock clips
and any media placed by hand in composition/assets.

Refuses to run before delivery (no finalized MP4 or no verification file) unless --force. `--keep-render`
keeps render/render.mp4 for a later `heditor splice` of new openings onto this cut.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REGENERABLE_ASSETS = {
    "master.wav", "premaster.wav", "music-bed.wav", "sound-design.wav", "voice-master.wav", "voice-raw.wav",
    "matte-person.mp4", "alpha-small.webm", "camera-alpha.webm", "camera-matte-src.mp4",
}
CAMERA_PREFIX = "camera-"
CAMERA_SUFFIXES = {".mp4", ".mov", ".webm", ".mkv"}
CACHE_SUFFIXES = {".npy", ".npz"}
SILENT_RENDERS = {"render.mp4", "video.mp4"}
PROTECTED_TOP = {"source", "gen"}


def _protected(rel: Path) -> bool:
    return bool(rel.parts) and rel.parts[0] in PROTECTED_TOP


def finals(work: Path) -> list[Path]:
    """Finalized MP4s: render/<name>.mp4 plus the file named in qa/final-verification.json (finalize may write it
    outside the work dir)."""
    found = set()
    render = work / "render"
    if render.is_dir():
        found.update(p for p in render.glob("*.mp4") if p.name not in SILENT_RENDERS)
    verification = work / "qa/final-verification.json"
    if verification.is_file():
        try:
            named = Path(json.loads(verification.read_text()).get("file", ""))
        except ValueError:
            named = Path()
        if named.name and named.is_file() and named.name not in SILENT_RENDERS:
            found.add(named)
    return sorted(found)


def delivered(work: Path) -> bool:
    if not finals(work):
        return False
    return (work / "qa/final-verification.json").is_file() or (work / "long.json").is_file()


def plan(work: Path, keep_render: bool = False) -> list[Path]:
    """Files that `heditor clean` would remove, in a stable order."""
    out: list[Path] = []
    render = work / "render"
    if not keep_render:
        out += [render / name for name in sorted(SILENT_RENDERS) if (render / name).is_file()]
    if (render / "segments").is_dir():
        out += sorted(p for p in (render / "segments").rglob("*") if p.is_file())
    if (work / "clips").is_dir():
        out += sorted(p for p in (work / "clips").glob("*.mp4") if p.is_file())
    assets = work / "composition/assets"
    if assets.is_dir():
        for p in sorted(assets.rglob("*")):
            if not p.is_file():
                continue
            name = p.name
            if name in REGENERABLE_ASSETS or (name.startswith(CAMERA_PREFIX) and p.suffix.lower() in CAMERA_SUFFIXES):
                out.append(p)
    for p in sorted(work.rglob("*")):
        if not p.is_file() or _protected(p.relative_to(work)):
            continue
        rel = p.relative_to(work)
        if p.suffix.lower() in CACHE_SUFFIXES:
            out.append(p)
        elif rel.parts[0] == "qa" and p.suffix.lower() == ".png":
            out.append(p)
    seen, unique = set(), []
    for p in out:
        if p not in seen and not _protected(p.relative_to(work)):
            seen.add(p)
            unique.append(p)
    return unique


def clean(work: Path, dry_run: bool = False, force: bool = False, keep_render: bool = False) -> dict:
    work = work.resolve()
    if not (work / "plan.json").is_file() and not (work / "prepare.py").is_file() and not (work / "long.json").is_file():
        raise SystemExit(f"not a heditor work dir: {work}")
    if not force and not delivered(work):
        raise SystemExit("refusing: no finalized MP4 with qa/final-verification.json in this work dir "
                         "(run heditor finalize first, or pass --force)")
    targets = plan(work, keep_render)
    size = sum(p.stat().st_size for p in targets)
    if not dry_run:
        for p in targets:
            p.unlink(missing_ok=True)
        for d in sorted((p for p in work.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
            if not _protected(d.relative_to(work)) and not any(d.iterdir()):
                d.rmdir()
    report = {"work": str(work), "dry_run": dry_run, "files": len(targets), "bytes": size,
              "kept_finals": [p.name for p in finals(work)]}
    if not dry_run:
        (work / "qa").mkdir(exist_ok=True)
        (work / "qa/clean.json").write_text(json.dumps(
            {**report, "removed": [str(p.relative_to(work)) for p in targets]}, ensure_ascii=False, indent=1))
    return report


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print("usage: heditor clean <work> [--dry-run] [--force] [--keep-render]")
        return 2
    report = clean(Path(args[0]), "--dry-run" in argv, "--force" in argv, "--keep-render" in argv)
    verb = "would free" if report["dry_run"] else "freed"
    print(f"{verb} {report['bytes'] / 2**20:.0f} MB in {report['files']} files; finals kept: "
          f"{', '.join(report['kept_finals']) or 'none'}")
    if not report["dry_run"]:
        print("rebuild later with: heditor prepare <work> && heditor produce <work> ... && heditor render <work>")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
