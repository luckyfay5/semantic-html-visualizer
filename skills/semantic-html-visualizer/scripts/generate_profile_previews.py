#!/usr/bin/env python3
"""Generate real-content HTML previews for recommended profiles."""
from __future__ import annotations

import argparse
import copy
import html
import json
from pathlib import Path
from typing import Any

import recommend_profiles
import scaffold_html

REPRESENTATIVE_TYPES = {
    "formula-block", "equation", "theorem", "lemma", "proof", "problem", "solution", "hint",
    "quote", "teacher-quote", "life-example", "concept-bridge", "reflection-question",
    "compare", "key-points", "chain", "demo", "visual-demo", "image", "figure", "table",
    "highlight", "callout", "abstract", "code", "citation-note", "related-work", "metric",
    "checklist", "speaker-stream", "video",
}


def preview_manifest(manifest: dict[str, Any], max_sections: int, max_blocks: int) -> dict[str, Any]:
    out = copy.deepcopy(manifest)
    sections = manifest.get("sections") or []
    picked = []
    for sec in sections[:max_sections]:
        new_sec = copy.deepcopy(sec)
        blocks = list(sec.get("blocks") or []) if isinstance(sec, dict) else []
        chosen = []
        for block in blocks:
            if len(chosen) >= max_blocks:
                break
            if isinstance(block, dict):
                chosen.append(copy.deepcopy(block))
        if chosen and not any((b.get("type", "") in REPRESENTATIVE_TYPES) for b in chosen if isinstance(b, dict)):
            for block in blocks[max_blocks:]:
                if isinstance(block, dict) and block.get("type", "") in REPRESENTATIVE_TYPES:
                    chosen[-1] = copy.deepcopy(block)
                    break
        if isinstance(new_sec, dict):
            new_sec["blocks"] = chosen
            picked.append(new_sec)
    if not picked:
        picked = [{"title": manifest.get("title", "Preview"), "blocks": [{"type": "paragraph", "text": manifest.get("body", "")}]}]
    out["sections"] = picked
    source_note = manifest.get("source_note") or ""
    out["source_note"] = source_note + (" · profile preview" if source_note else "profile preview")
    return out


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_preview_gallery(output_dir: Path, outputs: list[dict[str, Any]]) -> Path:
    cards = []
    for item in outputs:
        rel = Path(str(item["html"])).name
        profile = html.escape(str(item.get("profile") or "profile"))
        why = html.escape("; ".join(map(str, item.get("why") or [])))
        risk = html.escape("; ".join(map(str, item.get("risk") or [])))
        cards.append(
            f'<article class="preview-card"><header><h2>{profile}</h2>'
            f'<a href="{rel}" target="_blank" rel="noreferrer">Open full preview</a></header>'
            f'<iframe src="{rel}" title="{profile} preview"></iframe>'
            f'<details open><summary>Why this profile</summary><p>{why or "General compatibility"}</p>'
            f'<p class="risk">{risk}</p></details></article>'
        )
    page = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Profile previews</title>
<style>
body{margin:0;font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#f7f3ea;color:#17213a}
.wrap{width:min(1280px,calc(100% - 32px));margin:32px auto 56px}
h1{font-size:clamp(1.8rem,4vw,3rem);margin:.2rem 0}.lede{max-width:72ch;line-height:1.6;color:#566070}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:18px}.preview-card{background:white;border:1px solid #d8cbb7;border-radius:16px;padding:14px;box-shadow:0 12px 30px rgba(0,0,0,.06)}
.preview-card header{display:flex;align-items:center;justify-content:space-between;gap:1rem}.preview-card h2{font-size:1rem;margin:.2rem 0}.preview-card a{font-size:.82rem;color:#24436b}
iframe{width:100%;height:560px;border:1px solid #ddd;border-radius:10px;background:white}summary{cursor:pointer;font-weight:700;margin:.7rem 0 .25rem}.risk{color:#75685a}
</style>
</head>
<body><main class="wrap"><h1>Profile previews</h1><p class="lede">Real-content previews for comparing visual direction. Use these as a choice aid; the source manifest remains the same.</p><div class="grid">""" + "".join(cards) + """</div></main></body></html>
"""
    index_path = output_dir / "index.html"
    index_path.write_text(page, encoding="utf-8")
    return index_path


def generate(manifest_path: Path, output_dir: Path, profile_index_path: Path, top: int, max_sections: int, max_blocks: int) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    index = json.loads(profile_index_path.read_text(encoding="utf-8"))
    report = recommend_profiles.recommend(manifest, index, top)
    output_dir.mkdir(parents=True, exist_ok=True)
    short_manifest = preview_manifest(manifest, max_sections, max_blocks)
    outputs: list[dict[str, Any]] = []
    for candidate in report.get("candidates", []):
        slug = str(candidate.get("profile") or candidate.get("id") or candidate.get("slug"))
        pm = copy.deepcopy(short_manifest)
        pm["profile"] = slug
        name = candidate.get("name") or slug
        pm["subtitle"] = (pm.get("subtitle") or "") + (f" · {name} preview" if pm.get("subtitle") else f"{name} preview")
        profile = scaffold_html.resolve_profile(slug, pm)
        html_text = scaffold_html.build(pm, profile)
        html_path = output_dir / f"{slug}.html"
        manifest_out = output_dir / f"{slug}.manifest.json"
        html_path.write_text(html_text, encoding="utf-8")
        write_json(manifest_out, pm)
        outputs.append({
            "profile": slug,
            "html": str(html_path),
            "manifest": str(manifest_out),
            "why": candidate.get("why", []),
            "risk": candidate.get("risk", []),
        })
    result = {"source_manifest": str(manifest_path), "output_dir": str(output_dir), "previews": outputs}
    write_json(output_dir / "preview-index.json", result)
    gallery_path = write_preview_gallery(output_dir, outputs)
    result["gallery_html"] = str(gallery_path)
    write_json(output_dir / "preview-index.json", result)
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate real-content preview HTML files for top recommended profiles.")
    ap.add_argument("manifest", type=Path)
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--profile-index", type=Path, default=Path(__file__).resolve().parents[1] / "references" / "profile-index.json")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--max-sections", type=int, default=2)
    ap.add_argument("--max-blocks", type=int, default=5)
    args = ap.parse_args()
    result = generate(args.manifest, args.output_dir, args.profile_index, args.top, args.max_sections, args.max_blocks)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
