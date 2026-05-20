#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "semantic-html-visualizer"
DIST = ROOT / "dist"
DEFAULT_OUT = DIST / "semantic-html-visualizer-skill.zip"
CHATGPT_OUT = DIST / "skill.zip"

EXCLUDE_DIRS = {
    "__MACOSX", "__pycache__", ".pytest_cache", ".git", ".github", "out", "_build", "dist",
    "few_shots", "local_few_shots", "scratch",
}
EXCLUDE_NAMES = {
    ".DS_Store", "CLEANUP_REPORT.json", "SCHEMA_CLEANUP_REPORT.json", "SEMANTIC_SCHEMA_CLEANUP_REPORT.json",
}
EXCLUDE_PREFIXES = ("._",)
EXCLUDE_SUFFIXES = (".pyc", ".pyo", ".log")


def should_skip(rel: Path) -> bool:
    if any(part in EXCLUDE_DIRS for part in rel.parts):
        return True
    if rel.name in EXCLUDE_NAMES:
        return True
    if rel.name.startswith(EXCLUDE_PREFIXES):
        return True
    if rel.name.endswith(EXCLUDE_SUFFIXES):
        return True
    return False


def write_zip(out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(SKILL.rglob("*")):
            rel = path.relative_to(SKILL)
            if path.is_file() and not should_skip(rel):
                zf.write(path, path.relative_to(SKILL.parent))
    print(f"wrote {out} ({out.stat().st_size:,} bytes)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Package the semantic-html-visualizer skill from the repository.")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Descriptive release zip path.")
    ap.add_argument("--also-skill-zip", action="store_true", help="Also write dist/skill.zip for upload platforms that require this filename.")
    args = ap.parse_args()
    write_zip(args.out)
    if args.also_skill_zip:
        write_zip(CHATGPT_OUT)


if __name__ == "__main__":
    main()
