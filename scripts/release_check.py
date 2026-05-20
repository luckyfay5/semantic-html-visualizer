#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "semantic-html-visualizer"
BUILD = ROOT / "_build" / "release-check"

FORBIDDEN_NAMES = {".DS_Store", "__MACOSX", "__pycache__"}
FORBIDDEN_PREFIXES = ("._",)
FORBIDDEN_SUBSTRINGS = ("local_few_shots", "few_shots")

def run(cmd: list[str], cwd: Path = SKILL) -> None:
    print("$", " ".join(map(str, cmd)))
    subprocess.run(cmd, cwd=cwd, check=True)


def scan_public_hygiene() -> None:
    bad_files: list[str] = []
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or "dist" in path.parts or "_build" in path.parts:
            continue
        rel = path.relative_to(ROOT)
        if path.name in FORBIDDEN_NAMES or path.name.startswith(FORBIDDEN_PREFIXES) or any(part in FORBIDDEN_SUBSTRINGS for part in rel.parts):
            bad_files.append(str(rel))
    if bad_files:
        raise SystemExit("forbidden public-package files: " + ", ".join(bad_files[:20]))


def main() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    scan_public_hygiene()
    run(["python", "-m", "py_compile", *map(str, sorted((SKILL / "scripts").glob("*.py")))], cwd=ROOT)
    run(["python", "scripts/validate_profile_index.py", "references/profile-index.json"])
    examples = [
        ("examples/editorial-article.manifest.json", "editorial.html"),
        ("examples/course-note.manifest.json", "course.html"),
        ("examples/research-brief.manifest.json", "research.html"),
        ("examples/report-metrics.manifest.json", "report.html"),
        ("examples/math-extension.manifest.json", "math-extension.html"),
        ("examples/transcript-companion.manifest.json", "transcript.html"),
    ]
    results = []
    for manifest, name in examples:
        out = BUILD / name
        report = BUILD / (Path(name).stem + ".report.json")
        run(["python", "scripts/render_semantic_html.py", manifest, str(out), "--profile", "auto", "--report", str(report), "--quiet"])
        data = json.loads(report.read_text(encoding="utf-8"))
        if not data.get("ok"):
            raise SystemExit(f"render report failed: {report}")
        results.append({"manifest": manifest, "output": str(out), "profile": data.get("chosen_profile") or data.get("selected_profile")})

    preview_dir = BUILD / "previews"
    run(["python", "scripts/render_semantic_html.py", "examples/editorial-article.manifest.json", str(BUILD / "preview-test.html"), "--profile", "auto", "--previews", "--preview-dir", str(preview_dir), "--quiet"])
    if not (preview_dir / "index.html").exists():
        raise SystemExit("preview index.html was not generated")

    gallery_html = sorted((ROOT / "gallery" / "html").glob("*.html"))
    gallery_images = sorted((ROOT / "gallery" / "images").glob("*.png"))
    expected_gallery = len(json.loads((SKILL / "references" / "profile-index.json").read_text(encoding="utf-8")).get("profiles", []))
    if len(gallery_html) != expected_gallery or len(gallery_images) != expected_gallery:
        raise SystemExit(f"gallery must contain {expected_gallery} html previews and {expected_gallery} png thumbnails")

    run(["python", "scripts/package_skill.py", "--also-skill-zip"], cwd=ROOT)
    for out in [ROOT / "dist" / "semantic-html-visualizer-skill.zip", ROOT / "dist" / "skill.zip"]:
        if not out.exists():
            raise SystemExit(f"missing package: {out}")
        with zipfile.ZipFile(out) as zf:
            names = zf.namelist()
            forbidden = [n for n in names if any(part in n.split("/") for part in ["__MACOSX", "__pycache__", "few_shots", "local_few_shots"]) or Path(n).name == ".DS_Store" or Path(n).name.startswith("._")]
            if forbidden:
                raise SystemExit(f"forbidden files inside {out}: {forbidden[:10]}")

    (BUILD / "summary.json").write_text(json.dumps({"ok": True, "results": results, "gallery_html": len(gallery_html), "gallery_images": len(gallery_images)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("release check ok")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
