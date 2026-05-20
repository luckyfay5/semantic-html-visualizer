#!/usr/bin/env python3
"""Public-package smoke test for semantic-html-visualizer."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable
TEXT_SUFFIXES = {".md", ".json", ".py", ".html", ".yaml", ".yml", ".txt", ".css", ".sh"}
PRIVATE_PATTERNS: list[str] = []


def run(cmd: list[str], cwd: Path = ROOT) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return proc.returncode, proc.stdout


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def scan_private_strings() -> list[str]:
    hits: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel = path.relative_to(ROOT)
        if rel.as_posix() == "scripts/smoke_test_package.py":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern in PRIVATE_PATTERNS:
            if re.search(pattern, text, flags=re.I):
                hits.append(f"{rel}: {pattern}")
                break
    return hits


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, Any] = {}

    required = [
        "SKILL.md",
        "agents/openai.yaml",
        "references/profile-index.json",
        "references/visual-contracts.json",
        "scripts/render_semantic_html.py",
        "scripts/audit_content_preservation.py",
        "scripts/generate_profile_previews.py",
        "scripts/validate_html.py",
        "scripts/qa_html.py",
    ]
    for rel in required:
        if not (ROOT / rel).exists():
            errors.append(f"missing required file: {rel}")

    forbidden = []
    for path in ROOT.rglob("*"):
        name = path.name
        if name in {".DS_Store", "__MACOSX", "__pycache__"} or name.startswith("._") or name.endswith(".pyc"):
            forbidden.append(str(path.relative_to(ROOT)))
    checks["forbidden_metadata_count"] = len(forbidden)
    if forbidden:
        errors.append(f"forbidden metadata/cache files present: {forbidden[:12]}")

    for rel in ["few_shots", "local_few_shots", "gallery/data/few-shots.json", "references/few-shot-index.json", "references/few-shot-gallery.md"]:
        if (ROOT / rel).exists():
            errors.append(f"private example material should not be bundled or registered: {rel}")

    private_hits = scan_private_strings()
    checks["private_string_hits"] = len(private_hits)
    if private_hits:
        errors.append("private/project-specific strings detected: " + "; ".join(private_hits[:12]))

    code, out = run([PYTHON, "scripts/validate_profile_index.py", "references/profile-index.json"])
    checks["validate_profile_index_exit"] = code
    if code != 0:
        errors.append("validate_profile_index failed")
        warnings.append(out[-1000:])

    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        html = tmpdir / "editorial.html"
        report = tmpdir / "editorial.report.json"
        previews = tmpdir / "previews"
        code, out = run([
            PYTHON,
            "scripts/render_semantic_html.py",
            "examples/editorial-article.manifest.json",
            str(html),
            "--profile",
            "auto",
            "--previews",
            "--preview-dir",
            str(previews),
            "--report",
            str(report),
            "--strict-profile-index",
        ])
        checks["sample_render_exit"] = code
        if code != 0:
            errors.append("sample render failed")
            warnings.append(out[-1200:])
        else:
            data = read_json(report)
            checks["sample_render_ok"] = bool(data.get("ok"))
            if not data.get("ok"):
                errors.append("sample render report is not ok")
            for rel in ["preview-index.json", "index.html"]:
                if not (previews / rel).exists():
                    errors.append(f"missing preview artifact: {rel}")

    result = {"ok": not errors, "errors": errors, "warnings": warnings, "checks": checks}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
