#!/usr/bin/env python3
"""Source-preservation audit for semantic-html-visualizer outputs.

This is an evidence-oriented smoke test, not a semantic judge. It checks that
manifest ids, required snippets, source media counts, and source anchors are
visible in the rendered HTML.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Iterable


class SourceParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.source_ids: list[str] = []
        self.block_types: list[str] = []
        self.images: list[dict[str, str]] = []
        self.mind_maps: list[dict[str, str]] = []
        self.videos: list[dict[str, str]] = []
        self.text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = {k: (v or "") for k, v in attrs}
        sid = data.get("data-source-id")
        if sid:
            self.source_ids.append(sid)
        btype = data.get("data-block-type")
        if btype:
            self.block_types.append(btype)
        if tag == "img":
            self.images.append(data)
            if data.get("data-mind-map-image") == "true":
                self.mind_maps.append(data)
        if tag == "video" or tag == "source":
            self.videos.append(data)

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.text.append(data.strip())


def norm(value: Any) -> str:
    return re.sub(r"\s+", "", str(value or ""))


def iter_sections(manifest: dict[str, Any]) -> Iterable[dict[str, Any]]:
    for sec in manifest.get("sections", []) or []:
        if isinstance(sec, dict):
            yield sec


def iter_blocks(manifest: dict[str, Any]) -> Iterable[dict[str, Any]]:
    for sec in iter_sections(manifest):
        sid = sec.get("id") or sec.get("source_id") or sec.get("source_ref")
        if sid or sec.get("title"):
            yield {
                "type": "section",
                "id": sid or sec.get("title"),
                "title": sec.get("title"),
                "required": sec.get("required", False),
            }
        for block in sec.get("blocks", []) or []:
            if isinstance(block, dict):
                yield block


def snippet_fields(block: dict[str, Any]) -> list[tuple[str, str]]:
    fields: list[tuple[str, str]] = []
    for key in ("required_text", "source_quote"):
        if block.get(key):
            fields.append((key, str(block[key])))
    btype = str(block.get("type") or "paragraph").lower()
    if block.get("required") is True:
        if btype in {"paragraph", "text", "quote", "pull-quote", "highlight", "callout", "note", "warning", "teacher-quote", "concept-bridge", "reflection-question"}:
            for key in ("text", "body", "quote"):
                value = block.get(key)
                if value:
                    fields.append((key, str(value)[:80]))
                    break
    return fields


def block_id(block: dict[str, Any]) -> str:
    return str(block.get("id") or block.get("source_id") or block.get("source_ref") or "").strip()


def audit(manifest_path: Path, html_path: Path) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    html = html_path.read_text(encoding="utf-8")
    parser = SourceParser()
    parser.feed(html)

    ids = set(parser.source_ids)
    text_norm = norm(" ".join(parser.text))
    html_formula_norm = norm(html.replace("\\", ""))
    errors: list[str] = []
    warnings: list[str] = []

    for block in iter_blocks(manifest):
        btype = str(block.get("type") or "paragraph")
        bid = block_id(block)
        required = block.get("required", False)
        if required is True and bid and bid not in ids:
            errors.append(f"missing required source id: {bid}")
        for field, value in snippet_fields(block):
            value_norm = norm(value)
            if value_norm and value_norm not in text_norm:
                label = bid or btype
                errors.append(f"{label}: missing text snippet from {field}")
        formula = block.get("formula") or block.get("tex")
        if formula:
            snippet = norm(str(formula).replace("\\", ""))[:24]
            if snippet and snippet not in html_formula_norm:
                warnings.append(f"{bid or btype}: formula snippet not obviously found")

    expected_media = manifest.get("source_media_count")
    if expected_media is not None:
        try:
            expected = int(expected_media)
            if expected != len(parser.images):
                errors.append(f"source media count mismatch: manifest={expected}, html={len(parser.images)}")
        except (TypeError, ValueError):
            warnings.append("source_media_count is not an integer")

    expected_video = manifest.get("source_video_count")
    if expected_video is not None:
        try:
            expected = int(expected_video)
            if expected != len(parser.videos):
                errors.append(f"source video count mismatch: manifest={expected}, html={len(parser.videos)}")
        except (TypeError, ValueError):
            warnings.append("source_video_count is not an integer")

    expected_mind_maps = manifest.get("mind_map_count")
    if expected_mind_maps is not None:
        try:
            expected = int(expected_mind_maps)
            if expected != len(parser.mind_maps):
                errors.append(f"mind-map count mismatch: manifest={expected}, html={len(parser.mind_maps)}")
        except (TypeError, ValueError):
            warnings.append("mind_map_count is not an integer")

    for m in re.finditer(r"<img\b([^>]*)>", html, flags=re.I):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        src = attrs.get("src", "")
        after = attrs.get("data-anchor-after")
        before = attrs.get("data-anchor-before")
        if after:
            marker = f'data-source-id="{after}"'
            pos = html.find(marker)
            if pos < 0 or pos > m.start():
                errors.append(f"image {src} is not after anchor {after}")
        if before:
            marker = f'data-source-id="{before}"'
            pos = html.find(marker)
            if 0 <= pos < m.start():
                errors.append(f"image {src} is not before anchor {before}")

    return {
        "manifest": str(manifest_path),
        "html": str(html_path),
        "coverage": {
            "source_ids_rendered": len(ids),
            "block_type_markers": len(parser.block_types),
            "images": len(parser.images),
            "mind_maps": len(parser.mind_maps),
            "videos_or_sources": len(parser.videos),
        },
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Audit whether source-grounded manifest content appears in rendered HTML.")
    ap.add_argument("manifest", type=Path)
    ap.add_argument("html", type=Path)
    args = ap.parse_args()
    result = audit(args.manifest, args.html)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
